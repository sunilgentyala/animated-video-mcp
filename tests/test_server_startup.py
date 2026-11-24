import os
import subprocess
import sys
import unittest


class ServerStartupTests(unittest.TestCase):
    def test_server_constructs_with_real_dependencies(self):
        code = '''
import os
import secrets
import tempfile
with tempfile.TemporaryDirectory() as root:
    os.environ['VIDEO_DATA'] = root
    os.environ['VIDEO_TOKEN'] = secrets.token_hex(32)
    os.environ['VIDEO_SIGNING_KEY'] = secrets.token_hex(32)
    os.environ['VIDEO_PUBLIC_URL'] = 'https://video.example.com'
    os.environ['VIDEO_ALLOWED_ORIGINS'] = 'https://www.perplexity.ai'
    from video_tool.server import app, mcp
    assert callable(app), 'ASGI app is not callable'
    assert mcp is not None, 'MCP server was not constructed'
'''
        env = os.environ.copy()
        env.pop('PYTHONPATH', None)
        result = subprocess.run(
            [sys.executable, '-I', '-c', code],
            env=env, capture_output=True, text=True, timeout=60,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == '__main__':
    unittest.main()
