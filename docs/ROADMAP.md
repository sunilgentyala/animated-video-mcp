# Roadmap and release gates

Maintainer: Sunil Gentyala. This is a roadmap, not a statement that the features below are shipped.

## Milestone 1, Import the original Python implementation
- Import the reviewed Python source package, example storyboard, tests, dependency files, Dockerfile, CI workflow, and operating skill.
- Preserve the separation between original code and external dependencies.
- Replace historical Agnes-adapter wording in the skill and gap checklist.
- Inspect the resulting commit author and committer metadata.

Acceptance: a clean checkout contains the complete source and can execute the documented local workflow.

## Milestone 2, Reproduce local rendering evidence
- Install and review dependencies in a supported Python environment.
- Run core and storage tests; report skipped tests explicitly.
- Render the included 180-second storyboard.
- Check actual duration, stream presence, narration lengths, full decoding, and artifact hash.
- Watch and listen to the entire output before recording owner acceptance.

Acceptance: publish reproducible commands and results tied to the tested commit. Do not infer human review from automated media checks.

## Milestone 3, Validate MCP and protected delivery
- Execute authentication, origin/host, tool-discovery, creation, and status tests.
- Confirm MCP clients cannot approve their own rendering jobs.
- Test signed links, expiration, changed artifacts, and unavailable output.
- Verify SDK version compatibility and ASGI lifespan behavior.

Acceptance: a real MCP client completes the draft-to-reviewed-download workflow.

## Milestone 4, Deploy and verify with Claude Code
- Build the Docker image and review runtime permissions.
- Configure HTTPS, independent secrets, resource limits, and safe logging.
- Connect the actual deployed MCP endpoint to Claude Code.
- Exercise the complete workflow from that client.

Acceptance: demonstrable Claude Code integration on the deployed endpoint, not merely an SDK-compatible server.

## Later work
Additional animation templates, narration/timeline editing, a review dashboard, cancellation, checkpoint recovery, immutable artifact storage, retention, provider adapters, and stronger deployment security. Prioritize against tested user needs rather than adding empty directories or copying competitor feature lists.

## Release blockers
Do not publish production-ready claims until source import, dependency resolution, runtime tests, Docker validation, Claude Code acceptance on the deployed endpoint, audiovisual review, and security review have been completed and documented.
