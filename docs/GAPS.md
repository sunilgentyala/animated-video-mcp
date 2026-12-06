# Integration gap analysis

These are requirements to verify, not findings that Agnes lacks each feature. No upstream runtime audit has been performed.

| Area | Required evidence before release |
| --- | --- |
| Agnes API contract | Pin upstream revision; inspect routes, authentication, job schema, errors and artifact retrieval. Do not invent endpoints. |
| MCP compatibility | Authenticated Streamable HTTP is tested from Claude Code (create, status, signed download). Other clients are untested. |
| Durable jobs | Prove recovery after worker restart; define retry, timeout and idempotency semantics. |
| Long-form output | Produce an animated 180–240 second integration fixture; inspect actual scenes and narration. |
| Verification | Check duration tolerance, audio/video tracks, full-file decoding and manual audiovisual review. Metadata alone does not establish animation quality. |
| Delivery | Test authorized MP4 download, URL expiration, access isolation and retention cleanup. |
| Security | Enforce authentication, per-user authorization, quotas, SSRF defenses, safe subprocess arguments, secret redaction and bounded storage. |
| Licensing | Review upstream code, media, voices and model terms separately. Preserve required notices. |
| Attribution | Inspect the first commit author and committer before promising GitHub contributor identity. |

Acceptance: no job is reported as completed until artifact verification succeeds. Failed or untested capabilities must remain explicitly labeled.
