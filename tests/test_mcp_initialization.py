import os
import subprocess
import sys
import unittest


INTEGRATION = r'''
import asyncio
import json
import os
import secrets
import socket
import tempfile
import uuid

import httpx
import uvicorn
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client


def payload(result):
    assert not result.isError, result
    return json.loads(next(item.text for item in result.content if item.type == 'text'))


async def exercise():
    from video_tool.server import app
    listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    listener.bind(('127.0.0.1', 0))
    listener.listen(128)
    listener.setblocking(False)
    port = listener.getsockname()[1]
    server = uvicorn.Server(uvicorn.Config(
        app, log_level='warning', lifespan='on',
        timeout_graceful_shutdown=3, access_log=False,
    ))
    task = asyncio.create_task(server.serve(sockets=[listener]))
    try:
        async with asyncio.timeout(10):
            while not server.started:
                if task.done():
                    await task
                    raise AssertionError('Server exited before startup')
                await asyncio.sleep(0.02)
        url = f'http://127.0.0.1:{port}/mcp'
        async with httpx.AsyncClient(timeout=5, trust_env=False) as probe:
            response = await probe.post(url, json={})
            assert response.status_code == 401, response.status_code
            response = await probe.post(url, json={}, headers={
                'Authorization': 'Bearer incorrect-token',
            })
            assert response.status_code == 401, response.status_code
            response = await probe.post(url, json={}, headers={
                'Authorization': 'Bearer ' + os.environ['VIDEO_TOKEN'],
                'Origin': 'https://untrusted.invalid',
            })
            assert response.status_code == 403, response.status_code
        headers = {
            'Authorization': 'Bearer ' + os.environ['VIDEO_TOKEN'],
            'Origin': 'https://www.perplexity.ai',
        }
        async with asyncio.timeout(25):
            async with httpx.AsyncClient(
                headers=headers, timeout=10, trust_env=False,
            ) as http_client:
                async with streamable_http_client(url, http_client=http_client) as (read, write, _):
                    async with ClientSession(read, write) as session:
                        initialized = await session.initialize()
                        assert initialized.protocolVersion
                        assert initialized.serverInfo.name == 'Sunil Animated Video'
                        assert initialized.capabilities.tools is not None
                        await session.send_ping()
                        tools = await session.list_tools()
                        names = {tool.name for tool in tools.tools}
                        assert names == {
                            'create_video_job', 'get_video_status', 'get_video_output',
                        }, names
                        storyboard = {
                            'title': 'MCP integration test',
                            'target_seconds': 180,
                            'scenes': [
                                {'title': f'Scene {i}',
                                 'narration': 'A sentence becomes smaller pieces.',
                                 'tokens': ['text', 'tokens']}
                                for i in range(6)
                            ],
                        }
                        arguments = {'storyboard': storyboard, 'idempotency_key': str(uuid.uuid4())}
                        created = payload(await session.call_tool('create_video_job', arguments))
                        jid = created['job_id']
                        assert str(uuid.UUID(jid)) == jid
                        assert created['state'] == 'awaiting_approval'
                        assert len(created['storyboard_sha256']) == 64
                        repeated = payload(await session.call_tool('create_video_job', arguments))
                        assert repeated['job_id'] == jid
                        status = payload(await session.call_tool('get_video_status', {'job_id': jid}))
                        assert status['job_id'] == jid
                        assert status['state'] == 'awaiting_approval'
                        assert status['report'] is None
                        blocked = await session.call_tool('get_video_output', {'job_id': jid})
                        assert blocked.isError, 'Unreviewed output must be blocked'
    finally:
        server.should_exit = True
        try:
            await asyncio.wait_for(task, timeout=8)
        finally:
            listener.close()


with tempfile.TemporaryDirectory() as root:
    os.environ['VIDEO_DATA'] = root
    os.environ['VIDEO_TOKEN'] = secrets.token_hex(32)
    os.environ['VIDEO_SIGNING_KEY'] = secrets.token_hex(32)
    os.environ['VIDEO_PUBLIC_URL'] = 'https://video.example.com'
    os.environ['VIDEO_ALLOWED_ORIGINS'] = 'https://www.perplexity.ai'
    asyncio.run(exercise())
'''


class MCPInitializationTests(unittest.TestCase):
    def test_live_http_initialization_and_tool_calls(self):
        env = os.environ.copy()
        env.pop('PYTHONPATH', None)
        result = subprocess.run(
            [sys.executable, '-I', '-c', INTEGRATION],
            env=env, capture_output=True, text=True, timeout=75,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == '__main__':
    unittest.main()
