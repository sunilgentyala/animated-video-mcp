# Containerized testing

The root Dockerfile remains the runtime image. Dockerfile.test is a separate test image; it installs the package and its real runtime dependencies, includes tests, and runs as UID 10001.

## Build and run

Run from the repository root with Docker installed and network access for the image, Debian packages, and Python dependencies:

```sh
docker build --pull -f Dockerfile.test -t animated-video-mcp:test .
docker run --rm --network none --read-only --tmpfs /tmp:rw,nosuid,nodev,size=128m animated-video-mcp:test
```

The test container needs no ports, host mounts, API keys, or .env file. Temporary test secrets are generated inside a child process and discarded. The build requires network access; the test run does not. Dependency ranges and the base-image tag are not locked, so this is an isolated test environment, not a bit-for-bit reproducible build.

## Scope

The default command discovers the existing core/storage/security tests and the new server-startup smoke test. The smoke test uses an isolated Python subprocess to import the installed application with actual MCP/Starlette dependencies and temporary configuration. Missing dependencies or incompatible SDK APIs fail the test rather than being mocked or skipped.

This test constructs the ASGI application but does not start an HTTP listener or exercise ASGI lifespan, MCP initialization, tool discovery, authenticated HTTP requests, rendering, downloads, or Perplexity connectivity. Those need integration tests; passing this suite is not a production-readiness claim.

To run only the startup smoke test:

```sh
docker run --rm --network none --read-only --tmpfs /tmp:rw,nosuid,nodev,size=128m animated-video-mcp:test python -m unittest discover -s tests -p test_server_startup.py -v
```

## Validation status

The image and new smoke test have not been executed when added: Docker is unavailable in the assistant execution environment. Record actual build/test output and the tested commit before reporting success. The test image is intentionally separate so adding it does not change the runtime image's default server command.
