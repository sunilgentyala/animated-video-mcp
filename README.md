<div align="center">
<img src="docs/assets/banner.svg" alt="Animated Video MCP — Plan. Animate. Verify. Deliver." width="100%" />

# Animated Video MCP

Original Python motion graphics with approval, verification, and MCP job tools.

Maintained by [Sunil Gentyala](https://github.com/sunilgentyala)
</div>

## Status

Python source is included in this branch. This is an early, constrained implementation—not a production-ready Perplexity plugin. It creates narrated English 2D token-tile animations from an explicit storyboard, not cinematic character footage or automatically researched articles.

In the development session, 19 core/storage/security tests passed and a 180.043-second example passed full-file decoding. These are historical local results, not a CI result for this commit. MCP runtime, dependency installation, Docker, and Perplexity integration remain unverified. Three HTTP tests in the earlier separate package were skipped; they are not included in this source-only import. No complete human audiovisual review is claimed.

## Architecture

```mermaid
flowchart TD
    A[MCP client] --> B[Authenticated API]
    B --> C[SQLite storyboard and job]
    C --> D[Local owner approval]
    D --> E[Exclusive rendering worker]
    E --> F[Animation and narration]
    F --> G[Media verification]
    G --> H[Owner review]
    H --> I[Signed MP4 delivery]
```

## Install and test

Linux (container) is the primary worker platform. Windows and macOS run the test suite in CI, and the Windows render path was exercised end to end with a 180 s job (full-file decode passed). Install Python 3.11+, FFmpeg with flite/libx264/AAC support, and DejaVu Sans.

```sh
python -m venv .venv
. .venv/bin/activate
pip install -e '.[test]'
python -m unittest discover -s tests -v
```

Dependencies are compatible ranges, not a resolved lockfile. Review and lock them before deployment. The server uses Python MCP SDK v1 APIs and deliberately excludes v2.

## Storyboard format

Create a JSON object with exactly `title`, `target_seconds`, and `scenes`. Target must be 180–240 seconds; provide 6–24 scenes. Each scene contains exactly `title`, `narration`, and `tokens` (1–3 short labels). Current text support is printable ASCII English. Narration may contain up to 280 characters, but measured speech must fit the equally allocated scene duration. All scenes use a slide-in/floating tile template at 640x360 and 12 fps.

## Local workflow

```sh
KEY=$(python -c 'import uuid; print(uuid.uuid4())')
video-tool create YOUR_STORYBOARD.json --key "$KEY"
video-tool status JOB_ID
video-tool approve JOB_ID --hash RETURNED_STORYBOARD_HASH
video-tool worker --once
video-tool status JOB_ID
```

Successful rendering leaves `data/artifacts/JOB_ID/final.mp4` and a verification report. It does not automatically complete the job. Watch/listen to the entire video, then:

```sh
video-tool review JOB_ID --accept
# or: video-tool review JOB_ID --reject
```

The CLI attestation is not independent proof that the video was watched. Protect administrative and filesystem access.

## MCP service

Generate two independent random secrets with `python -c 'import secrets; print(secrets.token_hex(32))'`. Export variables described in `.env.example`; creating that file does not automatically load it.

```sh
uvicorn video_tool.server:app --host 127.0.0.1 --port 8000 --workers 1
```

Run `video-tool worker` separately, using the same VIDEO_DATA directory. The intended deployed MCP URL is `https://YOUR_HOST/mcp`, behind your HTTPS proxy. Authenticate using `Authorization: Bearer VIDEO_TOKEN`. This is static bearer authentication, not OAuth discovery. Validate SDK imports, ASGI lifespan, MCP initialization, tool calls, and real Perplexity connectivity before claiming compatibility.

Tools: `create_video_job`, `get_video_status`, `get_video_output`. Approval and final review are local-owner CLI operations, deliberately not MCP tools. Signed download links expire after five minutes and are bearer capabilities.

## Configuration

| Setting | Meaning |
| --- | --- |
| VIDEO_DATA | Shared SQLite/artifact directory; defaults to ./data |
| VIDEO_TOKEN | API secret; at least 32 characters |
| VIDEO_SIGNING_KEY | Separate signing secret; at least 32 characters |
| VIDEO_PUBLIC_URL | External HTTPS origin with no path, query, or credentials |
| VIDEO_ALLOWED_ORIGINS | Comma-separated exact origins; defaults to https://www.perplexity.ai |
| VIDEO_FONT | Worker font path; defaults to system DejaVu Sans |

## Docker

```sh
docker build -t sunil-video:local .
docker volume create sunil-video-data
docker run --rm --name sunil-video-api --env-file .env -e VIDEO_DATA=/data -p 127.0.0.1:8000:8000 -v sunil-video-data:/data sunil-video:local
docker run --rm -v sunil-video-data:/data sunil-video:local video-tool --root /data worker
```

Verify named-volume permissions for UID 10001. Approve/review using the CLI in the API container. Docker build has not been verified. Add TLS, proxy request/rate limits, CPU/memory/disk restrictions, and query-string redaction before public exposure.

## Limitations and release gates

No dashboard, checkpoint resume, render-time cancellation, automatic retention, multi-tenancy, OAuth, arbitrary choreography, multilingual narration, or cloud footage generation. Interrupted jobs are failed explicitly, not resumed. Generated motion and narration quality require human review. Filesystem checks and a pre-download hash do not eliminate races from a malicious local writer; trusted storage is required. Dependencies, runtime adapter tests, Docker, real MCP clients, Perplexity, and security review remain release gates.

`docs/ROADMAP.md`, `docs/GAPS.md`, and the earlier operating skill include historical planning text. Source-import items in them are superseded by this commit; reconcile the remaining roadmap as runtime validation proceeds.

## Attribution

Original application code maintained by Sunil Gentyala. No upstream application code is vendored. Dependencies retain their own applicable notices and licenses. No project license is granted by this README. No AI co-author trailer is added; verify actual commit metadata separately.
