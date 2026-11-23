<div align="center">

<img src="docs/assets/banner.svg" alt="Animated Video MCP — Plan. Animate. Verify. Deliver." width="100%" />

# Animated Video MCP

An original Python motion-graphics project for reviewable video creation through MCP.

Maintained by [Sunil Gentyala](https://github.com/sunilgentyala)

[Project status](#project-status) · [Architecture](#architecture) · [Roadmap](docs/ROADMAP.md) · [Validation checklist](docs/GAPS.md)

</div>

---

## The idea

Turn an approved storyboard into a narrated, three-to-four-minute motion-graphics video, with explicit job states, independent media checks, owner review, and protected delivery.

The goal is a dependable workflow—not a short clip presented as a finished long-form animation.

## Project status

This branch currently contains documentation and an operating skill. The Python source package developed separately has **not been committed here**. There is no installable application, published release, deployed MCP endpoint, or verified Perplexity connection in this repository yet.

| Area | Status on this branch |
| --- | --- |
| Product scope and validation checklist | Available |
| Agent operating guidance | Available; not an installed tool |
| Python renderer and persistent worker | Awaiting source import and review |
| MCP server and protected downloads | Awaiting source import and integration tests |
| Reproducible test evidence and CI | Not available on this branch |
| Docker deployment | Not available on this branch |
| Perplexity acceptance test | Not performed |

No passing-build badge or installation command is shown because this branch does not yet contain executable source.

## Product principles

- **Original application code.** This project is not an Agnes fork or a renamed upstream application.
- **Actual motion.** The initial renderer direction is constrained 2D animation, not static slides described as cinematic footage.
- **Approval before execution.** Bind approval to the exact storyboard; keep owner review separate from model-generated requests.
- **Verify the artifact.** Check actual duration, audio/video streams, file integrity, and full decoding.
- **Report uncertainty.** Automated checks do not prove narration quality, visual continuity, or aesthetic quality.
- **Deliver real files.** Return only existing, authorized artifacts; never fabricate download links.

## Architecture

The following diagram describes the intended Python product, not a deployed service.

```mermaid
flowchart TD
    A[Perplexity or another MCP client] --> B[Authenticated MCP interface]
    B --> C[Validated storyboard and persistent job]
    C --> D[Owner approval]
    D --> E[Local rendering worker]
    E --> F[Animation and narration]
    F --> G[Media verification]
    G --> H[Owner audiovisual review]
    H --> I[Protected MP4 delivery]
```

## First implementation scope

| Capability | Intended first-version boundary |
| --- | --- |
| Input | Explicit JSON storyboard; not automatic article research |
| Animation | Original moving token tiles and explanatory text |
| Duration | 180–240 seconds, checked against the actual file |
| Narration | Local English speech; reject scene overruns rather than truncate |
| Execution | Single-owner local worker with persistent SQLite job records |
| Review | Successful media checks lead to review, not automatic completion |
| Delivery | Short-lived signed MP4 links from a configured deployment |

Cinematic character generation, arbitrary choreography, multilingual speech, multi-tenant hosting, and automatic source research are outside this initial scope.

## Documentation

- [Roadmap and release gates](docs/ROADMAP.md)
- [Integration and security validation checklist](docs/GAPS.md)
- [Operating skill](skills/animated-video/SKILL.md)

Some earlier checklist and skill wording references the original Agnes-bridge proposal. Treat those files as historical planning until they are reconciled with the Python source import. This README and the roadmap describe the current product direction.

## Research and dependencies

The project was informed by research into [Agnes](https://github.com/lcy362/agnes-video-generator), [Short Video Maker](https://github.com/gyoridavid/short-video-maker), [MoneyPrinterTurbo](https://github.com/harry0703/MoneyPrinterTurbo), [Manim](https://github.com/ManimCommunity/manim), [Remotion](https://github.com/remotion-dev/remotion), and [Motion Skills](https://github.com/iart-ai/motion-skills). These are research references, not claims of integration or endorsement.

Any dependencies or reused material retain their applicable licenses and notices. No license is granted by this README; consult a LICENSE file if one is added by the owner.

## Security and responsible operation

Do not put API tokens, signing keys, private source material, generated media, or job databases in commits. Before deployment, validate authentication, host/origin controls, request limits, artifact immutability, link expiration, retention, and dependency security. A generated skill file does not install a service or make it reachable from Perplexity.

## Maintainer

[Sunil Gentyala](https://github.com/sunilgentyala)

Commit author attribution must reflect actual commit metadata. Upstream attribution must be preserved wherever applicable.
