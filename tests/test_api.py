import time
from unittest.mock import MagicMock, patch

# ── Auth tests ──────────────────────────────────────────────────────────────


def test_save_and_load_token(tmp_path, monkeypatch):
    monkeypatch.setattr("src.api.auth.TOKEN_PATH", tmp_path / "token.json")
    from src.api.auth import load_token, save_token

    token = {
        "access_token": "abc123",
        "refresh_token": "refresh456",
        "expires_at": int(time.time()) + 3600,
        "athlete_id": 12345,
        "athlete_name": "romain_lemaire",
    }
    save_token(token)
    assert load_token() == token


def test_load_token_returns_none_when_missing(tmp_path, monkeypatch):
    monkeypatch.setattr("src.api.auth.TOKEN_PATH", tmp_path / "token.json")
    from src.api.auth import load_token

    assert load_token() is None


def test_get_access_token_returns_valid_token(tmp_path, monkeypatch):
    monkeypatch.setattr("src.api.auth.TOKEN_PATH", tmp_path / "token.json")
    from src.api.auth import get_access_token, save_token

    token = {
        "access_token": "valid_token",
        "refresh_token": "refresh456",
        "expires_at": int(time.time()) + 3600,
        "athlete_id": 12345,
        "athlete_name": "romain_lemaire",
    }
    save_token(token)
    assert get_access_token() == "valid_token"


def test_get_access_token_refreshes_expired_token(tmp_path, monkeypatch):
    monkeypatch.setattr("src.api.auth.TOKEN_PATH", tmp_path / "token.json")
    monkeypatch.setenv("STRAVA_CLIENT_ID", "123")
    monkeypatch.setenv("STRAVA_CLIENT_SECRET", "secret")
    from src.api.auth import get_access_token, save_token

    save_token({
        "access_token": "old_token",
        "refresh_token": "old_refresh",
        "expires_at": int(time.time()) - 100,
        "athlete_id": 12345,
        "athlete_name": "romain_lemaire",
    })

    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {
        "access_token": "new_token",
        "refresh_token": "new_refresh",
        "expires_at": int(time.time()) + 3600,
    }

    with patch("src.api.auth.requests.post", return_value=mock_resp):
        result = get_access_token()

    assert result == "new_token"
