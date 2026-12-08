import argparse
import base64
import getpass
import hashlib
import http.server
import json
import os
import secrets
import subprocess
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import webbrowser
from pathlib import Path


def write_private_json(path, content):
    descriptor, temporary_path = tempfile.mkstemp(prefix=".google-mcp-", dir=path.parent)
    try:
        with os.fdopen(descriptor, "w") as output:
            json.dump(content, output, indent=2)
            output.write("\n")
        os.replace(temporary_path, path)
    finally:
        if os.path.exists(temporary_path):
            os.unlink(temporary_path)


def configure_secret():
    config_path = Path.home() / ".config/opencode/opencode.json"
    config = json.loads(config_path.read_text())
    servers = [config["mcp"][name] for name in ("google-calendar", "google-drive")]
    secret = getpass.getpass("Google Workspace MCP client secret (hidden): ").strip()
    if not secret.startswith("GOCSPX-"):
        raise ValueError("Secret must start with GOCSPX-; nothing was saved")

    for server in servers:
        form = {"code": "x", "client_id": server["oauth"]["clientId"], "client_secret": secret,
                "redirect_uri": "http://127.0.0.1:19876/mcp/oauth/callback", "grant_type": "authorization_code"}
        request = urllib.request.Request("https://oauth2.googleapis.com/token", data=urllib.parse.urlencode(form).encode())
        try:
            with urllib.request.urlopen(request, timeout=30):
                raise ValueError("Unexpected verification response; nothing was saved")
        except urllib.error.HTTPError as error:
            response = json.load(error)
            if response.get("error") != "invalid_grant":
                raise ValueError("Google rejected the client credentials; nothing was saved") from None

    secret_dir = config_path.parent / "secrets"
    secret_dir.mkdir(mode=0o700, exist_ok=True)
    secret_path = secret_dir / "google-mcp-client-secret"
    descriptor = os.open(secret_path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(descriptor, "w") as output:
        output.write(secret)
    secret_path.chmod(0o600)
    for server in servers:
        server["oauth"]["clientSecret"] = "{file:~/.config/opencode/secrets/google-mcp-client-secret}"
    write_private_json(config_path, config)
    print("Secret verified for Calendar and Drive and saved locally. MCP enabled/disabled settings preserved.")


def authorize(server_name):
    config = json.loads(subprocess.check_output(["opencode", "debug", "config"], text=True, timeout=60))
    server = config["mcp"][server_name]
    oauth = dict(server["oauth"])
    oauth["clientSecret"] = read_saved_secret()
    redirect_uri = oauth.get("redirectUri", f"http://127.0.0.1:{oauth.get('callbackPort', 19876)}/mcp/oauth/callback")
    redirect = urllib.parse.urlparse(redirect_uri)
    if redirect.scheme != "http" or redirect.hostname not in ("127.0.0.1", "localhost"):
        raise ValueError("This helper requires a loopback HTTP redirect URI")
    if not oauth.get("clientId") or not oauth.get("scope"):
        raise ValueError("The server needs an existing OAuth clientId and scope")

    state = secrets.token_urlsafe(32)
    verifier = secrets.token_urlsafe(64)
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip("=")
    callback = {}

    class CallbackHandler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            request = urllib.parse.urlparse(self.path)
            parameters = urllib.parse.parse_qs(request.query)
            if request.path != redirect.path or parameters.get("state", [None])[0] != state:
                self.send_error(400, "Invalid OAuth callback")
                return
            callback.update({key: values[0] for key, values in parameters.items()})
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()
            self.wfile.write(b"Authorization received. Return to your terminal to confirm completion.")

        def log_message(self, format, *args):
            pass

    authorization_url = "https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode({
        "client_id": oauth["clientId"], "redirect_uri": redirect_uri,
        "response_type": "code", "scope": oauth["scope"], "state": state,
        "code_challenge": challenge, "code_challenge_method": "S256",
        "access_type": "offline", "prompt": "consent",
    })
    with http.server.HTTPServer((redirect.hostname, redirect.port or 80), CallbackHandler) as listener:
        listener.timeout = 1
        print(f"Opening Google authorization for {server_name}. Select your work account and approve access.", flush=True)
        if not webbrowser.open(authorization_url):
            print("Open this authorization URL in your browser:\n" + authorization_url, flush=True)
        deadline = time.monotonic() + 300
        while not callback and time.monotonic() < deadline:
            listener.handle_request()

    if callback.get("error"):
        raise ValueError("Google authorization was denied or failed")
    if not callback.get("code"):
        raise TimeoutError("No valid OAuth callback received within five minutes")
    form = {"client_id": oauth["clientId"], "code": callback["code"], "code_verifier": verifier,
            "redirect_uri": redirect_uri, "grant_type": "authorization_code"}
    if oauth.get("clientSecret"):
        form["client_secret"] = oauth["clientSecret"]
    request = urllib.request.Request("https://oauth2.googleapis.com/token", data=urllib.parse.urlencode(form).encode())
    with urllib.request.urlopen(request, timeout=30) as response:
        tokens = json.load(response)
    if not tokens.get("access_token") or not tokens.get("refresh_token"):
        raise ValueError("Google did not return both access and refresh tokens; existing credentials were preserved")

    storage_dir = Path(os.environ.get("XDG_DATA_HOME", str(Path.home() / ".local/share"))) / "opencode"
    auth_path = storage_dir / "mcp-auth.json"
    if not storage_dir.is_dir():
        raise ValueError("OpenCode data directory is missing")
    stored = json.loads(auth_path.read_text()) if auth_path.exists() else {}
    stored[server_name] = {"serverUrl": server["url"], "tokens": {
        "accessToken": tokens["access_token"], "refreshToken": tokens["refresh_token"],
        "expiresAt": time.time() + tokens.get("expires_in", 3600), "scope": tokens.get("scope", oauth["scope"]),
    }}
    write_private_json(auth_path, stored)
    print(f"Saved access and refresh tokens for {server_name}. Global MCP toggles were not changed.")


def read_saved_secret():
    secret_path = Path.home() / ".config/opencode/secrets/google-mcp-client-secret"
    secret = secret_path.read_text().strip()
    if not secret.startswith("GOCSPX-"):
        raise ValueError("Saved client secret is missing or malformed; run configure-secret first")

    return secret


def main():
    parser = argparse.ArgumentParser(description="Explicit Google OAuth for OpenCode MCP servers whose handshake skips authentication")
    parser.add_argument("server", choices=["configure-secret", "google-calendar", "google-drive"])
    arguments = parser.parse_args()
    try:
        if arguments.server == "configure-secret":
            configure_secret()
        else:
            authorize(arguments.server)
    except urllib.error.HTTPError as error:
        print(f"Google token exchange failed (HTTP {error.code}); no token values printed.")
        raise SystemExit(1)
    except (OSError, ValueError, TimeoutError, KeyError, subprocess.SubprocessError) as error:
        print(f"Authorization failed: {error}")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
