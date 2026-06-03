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


# ── Client tests ─────────────────────────────────────────────────────────────


def test_fetch_activities_assembles_pages_in_order():
    page_data = {
        1: [{"id": 1, "name": "Run A"}],
        2: [{"id": 2, "name": "Run B"}],
        3: [], 4: [],
    }

    def fake_get(url, headers=None, params=None):
        page = (params or {}).get("page", 1)
        mock = MagicMock()
        mock.status_code = 200
        mock.json.return_value = page_data.get(page, [])
        return mock

    with patch("src.api.client.requests.get", side_effect=fake_get):
        from src.api.client import fetch_activities
        result = fetch_activities("token", after=None, before=None)

    assert sorted(a["id"] for a in result) == [1, 2]


def test_fetch_activities_passes_after_param():
    def fake_get(url, headers=None, params=None):
        mock = MagicMock()
        mock.status_code = 200
        mock.json.return_value = []
        return mock

    with patch("src.api.client.requests.get", side_effect=fake_get) as mock_get:
        from src.api.client import fetch_activities
        fetch_activities("token", after=1700000000, before=None)

    first_call_params = mock_get.call_args_list[0][1]["params"]
    assert first_call_params["after"] == 1700000000


def test_fetch_gps_streams_uses_thread_pool():
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {
        "latlng": {"data": [[48.8, 2.3]]},
        "altitude": {"data": [100.0]},
        "time": {"data": [0]},
        "distance": {"data": [0.0]},
    }

    with patch("src.api.client.requests.get", return_value=mock_resp):
        with patch("src.api.client.ThreadPoolExecutor") as mock_pool_cls:
            mock_pool = MagicMock()
            mock_pool.__enter__ = MagicMock(return_value=mock_pool)
            mock_pool.__exit__ = MagicMock(return_value=False)
            mock_pool_cls.return_value = mock_pool

            from src.api.client import fetch_gps_streams
            fetch_gps_streams("token", [101, 102, 103])

    mock_pool_cls.assert_called_once_with(max_workers=4)
    assert mock_pool.submit.call_count == 3
