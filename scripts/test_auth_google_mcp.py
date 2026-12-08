import importlib.util
import io
import json
import tempfile
import unittest
import urllib.error
import urllib.parse
from contextlib import ExitStack, redirect_stdout
from pathlib import Path
from unittest.mock import Mock, patch


SPEC = importlib.util.spec_from_file_location("auth_google_mcp", Path(__file__).with_name("auth-google-mcp.py"))
AUTH = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(AUTH)


class GoogleAuthorizationTest(unittest.TestCase):
    def authorize(self, directory, callback_query, token_error=None):
        server = {"url": "https://example.com/mcp", "oauth": {"clientId": "test-client", "scope": "read"}}
        callback_handler = None

        def create_listener(address, handler_class):
            nonlocal callback_handler
            callback_handler = handler_class
            listener = Mock()
            listener.__enter__ = Mock(return_value=listener)
            listener.__exit__ = Mock(return_value=False)

            def receive_callback():
                handler = object.__new__(callback_handler)
                handler.path = "/mcp/oauth/callback?" + urllib.parse.urlencode(callback_query)
                handler.send_error = Mock()
                handler.send_response = Mock()
                handler.send_header = Mock()
                handler.end_headers = Mock()
                handler.wfile = io.BytesIO()
                handler.do_GET()

            listener.handle_request.side_effect = receive_callback
            return listener

        with ExitStack() as stack:
            stack.enter_context(patch.object(AUTH.subprocess, "check_output", return_value=json.dumps({"mcp": {"google-drive": server}})))
            stack.enter_context(patch.object(AUTH, "read_saved_secret", return_value="GOCSPX-test"))
            stack.enter_context(patch.object(AUTH.secrets, "token_urlsafe", return_value="expected-state"))
            stack.enter_context(patch.object(AUTH.http.server, "HTTPServer", side_effect=create_listener))
            stack.enter_context(patch.object(AUTH.webbrowser, "open", return_value=True))
            stack.enter_context(patch.object(AUTH.time, "monotonic", side_effect=[0, 0, 301]))
            stack.enter_context(patch.dict(AUTH.os.environ, {"XDG_DATA_HOME": directory}))
            token_request = stack.enter_context(patch.object(AUTH.urllib.request, "urlopen", side_effect=token_error))
            stack.enter_context(redirect_stdout(io.StringIO()))
            try:
                AUTH.authorize("google-drive")
            finally:
                self.token_request_count = token_request.call_count

    def test_denied_authorization_preserves_credentials(self):
        with tempfile.TemporaryDirectory() as directory:
            credentials = Path(directory) / "opencode"
            credentials.mkdir()
            auth_path = credentials / "mcp-auth.json"
            original = '{"existing": "credentials"}\n'
            auth_path.write_text(original)
            with self.assertRaisesRegex(ValueError, "denied"):
                self.authorize(directory, {"state": "expected-state", "error": "access_denied"})
            self.assertEqual(auth_path.read_text(), original)

    def test_state_mismatch_prevents_token_exchange(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(TimeoutError):
                self.authorize(directory, {"state": "wrong-state", "code": "test-code"})
            self.assertEqual(self.token_request_count, 0)

    def test_token_exchange_failure_preserves_credentials(self):
        with tempfile.TemporaryDirectory() as directory:
            credentials = Path(directory) / "opencode"
            credentials.mkdir()
            auth_path = credentials / "mcp-auth.json"
            original = '{"existing": "credentials"}\n'
            auth_path.write_text(original)
            error = urllib.error.HTTPError("https://example.com", 400, "Bad Request", {}, None)
            with self.assertRaises(urllib.error.HTTPError):
                self.authorize(directory, {"state": "expected-state", "code": "test-code"}, error)
            self.assertEqual(auth_path.read_text(), original)


if __name__ == "__main__":
    unittest.main()
