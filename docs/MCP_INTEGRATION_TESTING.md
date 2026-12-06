# Live HTTP MCP initialization test

`tests/test_mcp_initialization.py` is discovered automatically by the Docker test image and the existing GitHub Actions workflow. It requires the installed application and real MCP v1, HTTPX, and Uvicorn dependencies. Dependencies are not mocked and missing dependencies fail the test.

## Coverage

- Start the actual ASGI app with lifespan enabled on an OS-assigned loopback port.
- Reject missing/incorrect bearer tokens and an untrusted Origin.
- Connect the MCP v1 SDK Streamable HTTP client with the expected credentials and Origin.
- Complete the SDK initialize handshake, check server identity and tool capability, then ping.
- Discover exactly the three public tools; no owner-approval tool is exposed.
- Create a valid storyboard job through MCP, check idempotency, and retrieve its status.
- Verify that output retrieval returns an MCP tool error before owner approval/review.
- Shut down the server and discard temporary credentials and SQLite storage.

The client and server communicate over real loopback HTTP. Docker's `--network none` disables external networking, not communication within the container's loopback interface. This test requires no published ports, API keys, host mounts, narration, or rendered video.

## Run

```sh
docker build --pull -f Dockerfile.test -t animated-video-mcp:test .
docker run --rm --network none --read-only --tmpfs /tmp:rw,nosuid,nodev,size=128m animated-video-mcp:test
```

Run only this integration test:

```sh
docker run --rm --network none --read-only --tmpfs /tmp:rw,nosuid,nodev,size=128m animated-video-mcp:test python -m unittest discover -s tests -p test_mcp_initialization.py -v
```

Or, after installing the package locally, run `python -m unittest discover -s tests -p test_mcp_initialization.py -v`. The child process uses isolated Python mode to import the installed package.

## Limits and validation status

This is a local integration test, not proof of remote deployment, OAuth, HTTPS proxy behavior, interoperability with clients other than Claude Code, media rendering, or successful reviewed downloads. The existing server is stateless; the test does not require a persistent MCP session ID. The test has not been executed in the assistant environment because the runtime dependencies and Docker are unavailable. A CI run must establish the actual result. This document extends the earlier scope described in CONTAINER_TESTING.md.
