import hashlib
import hmac
import os
import time
from urllib.parse import urlparse
from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings
from starlette.responses import FileResponse, JSONResponse
from .store import Store
from .security import sign, check_signature, artifact_path
from .render import digest_file

store=Store(os.getenv("VIDEO_DATA","./data"))
token=os.environ["VIDEO_TOKEN"]
signing=os.environ["VIDEO_SIGNING_KEY"]
public=os.environ["VIDEO_PUBLIC_URL"].rstrip("/")
u=urlparse(public)
if len(token)<32 or len(signing)<32 or token==signing:
    raise ValueError("Use two different random secrets of at least 32 characters")
if u.scheme!="https" or not u.netloc or u.path or u.query or u.fragment or u.username or u.password:
    raise ValueError("VIDEO_PUBLIC_URL must be a credential-free HTTPS origin")
allowed={o.strip() for o in os.getenv("VIDEO_ALLOWED_ORIGINS","").split(",") if o.strip()}
mcp=FastMCP("Sunil Animated Video",stateless_http=True,json_response=True,
    transport_security=TransportSecuritySettings(
        enable_dns_rebinding_protection=True,
        allowed_hosts=[u.netloc,"127.0.0.1:*","localhost:*"],
        allowed_origins=list(allowed)))

@mcp.tool()
def create_video_job(storyboard: dict, idempotency_key: str) -> dict:
    """Save a storyboard for local-owner approval. Does not start rendering."""
    row=store.create(storyboard,idempotency_key)
    return {"job_id":row["id"],"state":row["state"],"storyboard_sha256":row["hash"]}

@mcp.tool()
def get_video_status(job_id: str) -> dict:
    """Return persisted job status, errors and actual verification report."""
    row=store.get(job_id)
    return {"job_id":row["id"],"state":row["state"],"error":row["error"],"report":row["report"]}

@mcp.tool()
def get_video_output(job_id: str) -> dict:
    """Issue a short-lived bearer download link only after owner review."""
    row=store.get(job_id)
    if row["state"]!="completed":raise ValueError("Output requires successful verification and owner review")
    expires=int(time.time())+300
    return {"url":f"{public}/downloads/{job_id}?expires={expires}&signature={sign(signing,job_id,expires)}",
            "expires":expires,"report":row["report"]}

@mcp.custom_route("/downloads/{job_id}",methods=["GET"])
async def download(request):
    try:
        jid=request.path_params["job_id"]
        expiry=int(request.query_params.get("expires","0"))
        if not check_signature(signing,jid,expiry,request.query_params.get("signature","")):
            return JSONResponse({"error":"Invalid or expired link"},status_code=403)
        row=store.get(jid)
        if row["state"]!="completed":raise ValueError("Output not reviewed")
        path=artifact_path(store.root/"artifacts",jid)
        import asyncio
        digest=await asyncio.to_thread(digest_file,path)
        if not hmac.compare_digest(digest,row["report"]["sha256"]):raise ValueError("Output changed")
        return FileResponse(path,media_type="video/mp4",filename=f"{jid}.mp4",
            headers={"Cache-Control":"no-store","Referrer-Policy":"no-referrer"})
    except Exception:
        return JSONResponse({"error":"Output unavailable"},status_code=404)

inner=mcp.streamable_http_app()

class Auth:
    async def __call__(self,scope,receive,send):
        if scope["type"]!="http":
            return await inner(scope,receive,send)
        headers={k.lower():v for k,v in scope["headers"]}
        origin=headers.get(b"origin",b"").decode()
        if origin and origin not in allowed:
            return await JSONResponse({"error":"Origin rejected"},status_code=403)(scope,receive,send)
        if not scope["path"].startswith("/downloads/"):
            supplied=headers.get(b"authorization",b"")
            if not hmac.compare_digest(supplied,f"Bearer {token}".encode()):
                return await JSONResponse({"error":"Unauthorized"},status_code=401)(scope,receive,send)
        return await inner(scope,receive,send)

app=Auth()
