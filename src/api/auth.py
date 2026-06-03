from __future__ import annotations

import json
import os
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import requests
import typer
from dotenv import load_dotenv

load_dotenv()

TOKEN_PATH = Path.home() / ".strava_token.json"
_TOKEN_URL = "https://www.strava.com/oauth/token"
_AUTH_URL = "https://www.strava.com/oauth/authorize"
_CALLBACK_PORT = 8000


def load_token() -> dict[str, object] | None:
    if TOKEN_PATH.exists():
        return json.loads(TOKEN_PATH.read_text())
    return None


def save_token(token: dict[str, object]) -> None:
    TOKEN_PATH.write_text(json.dumps(token, indent=2))


def _refresh(refresh_token: str) -> dict[str, object]:
    resp = requests.post(_TOKEN_URL, data={
        "client_id": os.environ["STRAVA_CLIENT_ID"],
        "client_secret": os.environ["STRAVA_CLIENT_SECRET"],
        "grant_type": "refresh_token",
        "refresh_token": refresh_token,
    })
    if resp.status_code != 200:
        raise RuntimeError(f"Token refresh failed: {resp.text}")
    return resp.json()


def _oauth_flow() -> dict[str, object]:
    client_id = os.environ["STRAVA_CLIENT_ID"]
    auth_url = (
        f"{_AUTH_URL}?client_id={client_id}"
        f"&redirect_uri=http://localhost:{_CALLBACK_PORT}/callback"
        f"&response_type=code"
        f"&scope=read,activity:read_all,profile:read_all"
    )

    code_holder: dict[str, str] = {}

    class _CallbackHandler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            params = parse_qs(urlparse(self.path).query)
            if "code" in params:
                code_holder["code"] = params["code"][0]
                self.send_response(200)
                self.send_header("Content-type", "text/html")
                self.end_headers()
                self.wfile.write(b"<h1>Auth successful - close this tab.</h1>")
            else:
                self.send_response(400)
                self.end_headers()

        def log_message(self, fmt: str, *args: object) -> None:
            pass

    typer.echo("Opening browser for Strava authorization...")
    webbrowser.open(auth_url)
    server = HTTPServer(("localhost", _CALLBACK_PORT), _CallbackHandler)
    server.handle_request()
    server.server_close()

    if "code" not in code_holder:
        raise RuntimeError("No authorization code received.")

    resp = requests.post(_TOKEN_URL, data={
        "client_id": os.environ["STRAVA_CLIENT_ID"],
        "client_secret": os.environ["STRAVA_CLIENT_SECRET"],
        "code": code_holder["code"],
        "grant_type": "authorization_code",
    })
    if resp.status_code != 200:
        raise RuntimeError(f"Token exchange failed: {resp.text}")

    data = resp.json()
    athlete = data.get("athlete", {})
    firstname = athlete.get("firstname", "")
    lastname = athlete.get("lastname", "")
    return {
        "access_token": data["access_token"],
        "refresh_token": data["refresh_token"],
        "expires_at": data["expires_at"],
        "athlete_id": athlete.get("id"),
        "athlete_name": f"{firstname}_{lastname}".lower().strip("_").replace(" ", "_"),
    }


def get_access_token() -> str:
    """Return a valid Strava access token, refreshing or re-authing as needed."""
    token = load_token()

    if token and token["expires_at"] > time.time():
        return token["access_token"]

    if token and "refresh_token" in token:
        refreshed = _refresh(token["refresh_token"])
        updated = {**token, **refreshed}
        save_token(updated)
        return updated["access_token"]

    new_token = _oauth_flow()
    save_token(new_token)
    return new_token["access_token"]
