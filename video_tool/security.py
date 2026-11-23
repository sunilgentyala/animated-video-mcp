import hashlib
import hmac
import time
from pathlib import Path
from .core import identifier

def sign(key, jid, expires):
    identifier(jid)
    return hmac.new(key.encode(), f"{jid}:{expires}".encode(), hashlib.sha256).hexdigest()

def check_signature(key, jid, expires, signature, now=None):
    now = int(time.time()) if now is None else now
    return type(expires) is int and now <= expires <= now+300 and hmac.compare_digest(sign(key,jid,expires), signature)

def artifact_path(root, jid):
    identifier(jid)
    root = Path(root).resolve()
    path = (root / jid / "final.mp4").resolve()
    if not path.is_relative_to(root):
        raise ValueError("Output escaped storage root")
    return path
