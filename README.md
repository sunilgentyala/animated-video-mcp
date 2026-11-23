# Animated Video MCP

Maintainer: Sunil Gentyala (@sunilgentyala).

Status: design scaffold. No working renderer, MCP endpoint, or deployment is included yet.

## Goal
Allow MCP clients such as Perplexity to request 180–240 second animated videos through an authenticated bridge to an independently deployed Agnes application. Client compatibility must be integration-tested.

## Planned architecture
MCP client -> authenticated MCP bridge -> persistent job queue -> Agnes adapter -> media verification -> protected MP4 delivery.

## Proposed tools
- submit_video_job: validate a storyboard and create a job after explicit user approval.
- get_video_job_status: report actual persisted progress and failures.
- cancel_video_job: request cancellation, subject to provider support.
- get_video_output: return verified metadata and a protected download URL only after successful verification.

## Non-goals and limits
No promise of free upstream inference, fixed render latency, or consistent generated characters. Installing a skill does not install a renderer. Creating this repository does not connect it to Perplexity.

## Upstream references
- https://github.com/lcy362/agnes-video-generator
- https://github.com/lcy362/agnes-video-generator-skills

This scaffold does not vendor upstream code. Preserve applicable copyright and license notices if upstream material is incorporated. Do not import upstream commit history solely to disguise its provenance.

## Attribution
Do not add an AI co-author trailer. GitHub contributor attribution is determined by actual commit metadata; sole-contributor status has not been verified.
