# Data Foundation Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the current pandas-based, single-threaded Strava data pipeline with a typed, incremental Polars + Parquet pipeline with a Typer CLI.

**Architecture:** Typer CLI in `main.py` orchestrates three layers — `src/api/` (OAuth + threaded fetching), `src/data/` (Polars processing + Parquet storage), `src/viz/` (placeholder). All tests use mocked HTTP — no real Strava calls.

**Tech Stack:** Python 3.11+, Typer, requests, ThreadPoolExecutor, Polars, Parquet, gpxpy, python-dotenv, ruff, pytest

---

## File Map

| File | Action | Responsibility |
|---|---|---|
| `requirements.txt` | Modify | Add polars, typer, gpxpy; remove pandas; add ruff + pytest |
| `pyproject.toml` | Create | ruff + pytest config |
| `.env.example` | Create | Credential template |
| `src/__init__.py` | Create | Package marker |
| `src/api/__init__.py` | Create | Package marker |
| `src/api/auth.py` | Create | OAuth flow, token persistence, auto-refresh |
| `src/api/client.py` | Create | Threaded page fetch + GPS streams download |
| `src/data/__init__.py` | Create | Package marker |
| `src/data/activities.py` | Create | Polars pipeline, Parquet write, sync.json |
| `src/data/gpx.py` | Create | GPS streams → Polars DataFrame → Parquet |
| `src/viz/__init__.py` | Create | Package marker (placeholder) |
| `tests/__init__.py` | Create | Package marker |
| `tests/test_api.py` | Create | Tests for auth + client |
| `tests/test_data.py` | Create | Tests for activities + gpx |
| `main.py` | Modify | Rewrite with Typer — auth, export, status |
| `src/auth.py` | Delete | Replaced by src/api/auth.py |
| `src/export.py` | Delete | Replaced by src/data/activities.py |

---

## Task 0: Branch + Project Setup

**Files:**
- Modify: `requirements.txt`
- Create: `pyproject.toml`, `.env.example`, `src/__init__.py`, `src/api/__init__.py`, `src/data/__init__.py`, `src/viz/__init__.py`, `tests/__init__.py`

- [ ] **Step 1: Create the feature branch**

```bash
git checkout main && git pull origin main
git checkout -b feature/data-foundation
```

- [ ] **Step 2: Create directory structure and package markers**

```bash
mkdir -p src/api src/data src/viz tests
touch src/__init__.py src/api/__init__.py src/data/__init__.py src/viz/__init__.py tests/__init__.py
```

- [ ] **Step 3: Rewrite `requirements.txt`**

```
requests==2.31.0
polars==1.30.0
typer==0.12.5
gpxpy==1.6.2
python-dotenv==1.0.0
ruff==0.9.0
pytest==8.3.0
```

- [ ] **Step 4: Create `pyproject.toml`**

```toml
[tool.ruff]
line-length = 100
target-version = "py311"

[tool.ruff.lint]
select = ["E", "F", "I", "UP"]

[tool.pytest.ini_options]
testpaths = ["tests"]
```

- [ ] **Step 5: Create `.env.example`**

```
STRAVA_CLIENT_ID=your_client_id_here
STRAVA_CLIENT_SECRET=your_client_secret_here
```

- [ ] **Step 6: Install dependencies**

```bash
pip install -r requirements.txt
```

Expected: all packages install without errors.

- [ ] **Step 7: Commit**

```bash
git add requirements.txt pyproject.toml .env.example src/__init__.py src/api/__init__.py src/data/__init__.py src/viz/__init__.py tests/__init__.py
git commit -m "chore: project setup — polars, typer, ruff, pytest, directory structure"
```

---

## Task 1: `src/api/auth.py` — Token Management

**Files:**
- Create: `src/api/auth.py`
- Create: `tests/test_api.py` (token sections)

- [ ] **Step 1: Write the failing tests in `tests/test_api.py`**

```python
import json
import time
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest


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
        "expires_at": int(time.time()) - 100,  # expired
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
```

- [ ] **Step 2: Run tests — verify they fail**

```bash
pytest tests/test_api.py -v
```

Expected: `ModuleNotFoundError: No module named 'src.api.auth'`

- [ ] **Step 3: Create `src/api/auth.py`**

```python
import json
import os
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import requests
from dotenv import load_dotenv

load_dotenv()

TOKEN_PATH = Path.home() / ".strava_token.json"
_TOKEN_URL = "https://www.strava.com/oauth/token"
_AUTH_URL = "https://www.strava.com/oauth/authorize"
_CALLBACK_PORT = 8000


def load_token() -> dict | None:
    if TOKEN_PATH.exists():
        return json.loads(TOKEN_PATH.read_text())
    return None


def save_token(token: dict) -> None:
    TOKEN_PATH.write_text(json.dumps(token, indent=2))


def _refresh(refresh_token: str) -> dict:
    resp = requests.post(_TOKEN_URL, data={
        "client_id": os.environ["STRAVA_CLIENT_ID"],
        "client_secret": os.environ["STRAVA_CLIENT_SECRET"],
        "grant_type": "refresh_token",
        "refresh_token": refresh_token,
    })
    if resp.status_code != 200:
        raise RuntimeError(f"Token refresh failed: {resp.text}")
    return resp.json()


def _oauth_flow() -> dict:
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
                self.wfile.write(b"<h1>Auth successful — close this tab.</h1>")
            else:
                self.send_response(400)
                self.end_headers()

        def log_message(self, fmt: str, *args: object) -> None:  # suppress logs
            pass

    print("Opening browser for Strava authorization...")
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
    first = athlete.get("firstname", "")
    last = athlete.get("lastname", "")
    return {
        "access_token": data["access_token"],
        "refresh_token": data["refresh_token"],
        "expires_at": data["expires_at"],
        "athlete_id": athlete.get("id"),
        "athlete_name": f"{first}_{last}".lower().strip("_").replace(" ", "_"),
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
```

- [ ] **Step 4: Run tests — verify they pass**

```bash
pytest tests/test_api.py -v
```

Expected: 4 tests PASSED.

- [ ] **Step 5: Commit**

```bash
git add src/api/auth.py tests/test_api.py
git commit -m "feat: add token management — save, load, refresh (src/api/auth.py)"
```

---

## Task 2: `src/api/client.py` — Threaded Fetching

**Files:**
- Create: `src/api/client.py`
- Modify: `tests/test_api.py` (add client tests)

- [ ] **Step 1: Add client tests to `tests/test_api.py`**

Append to the file:

```python
# ── Client tests ─────────────────────────────────────────────────────────────


def test_fetch_activities_assembles_pages_in_order():
    page_data = {
        1: [{"id": 1, "name": "Run A"}],
        2: [{"id": 2, "name": "Run B"}],
        3: [], 4: [],  # end-of-pages signal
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
```

- [ ] **Step 2: Run tests — verify new tests fail**

```bash
pytest tests/test_api.py -v
```

Expected: 3 new tests fail with `ImportError`.

- [ ] **Step 3: Create `src/api/client.py`**

```python
from concurrent.futures import ThreadPoolExecutor, as_completed

import requests

_ACTIVITIES_URL = "https://www.strava.com/api/v3/athlete/activities"
_STREAMS_URL = "https://www.strava.com/api/v3/activities/{id}/streams"
_MAX_THREADS = 4
_PER_PAGE = 200
_STREAM_KEYS = "latlng,altitude,time,distance"


def _fetch_page(token: str, page: int, after: int | None, before: int | None) -> list[dict]:
    headers = {"Authorization": f"Bearer {token}"}
    params: dict[str, int] = {"per_page": _PER_PAGE, "page": page}
    if after is not None:
        params["after"] = after
    if before is not None:
        params["before"] = before
    resp = requests.get(_ACTIVITIES_URL, headers=headers, params=params)
    if resp.status_code != 200:
        raise RuntimeError(f"Strava API error {resp.status_code}: {resp.text}")
    return resp.json()


def fetch_activities(token: str, after: int | None, before: int | None) -> list[dict]:
    """Fetch all activity pages in parallel batches. Returns raw activity dicts."""
    all_activities: list[dict] = []
    page = 1

    while True:
        with ThreadPoolExecutor(max_workers=_MAX_THREADS) as executor:
            page_range = range(page, page + _MAX_THREADS)
            futures = {p: executor.submit(_fetch_page, token, p, after, before) for p in page_range}
            batch = {p: futures[p].result() for p in page_range}

        done = False
        for p in page_range:
            if not batch[p]:
                done = True
                break
            all_activities.extend(batch[p])

        if done:
            break
        page += _MAX_THREADS

    return all_activities


def _fetch_single_streams(token: str, activity_id: int) -> tuple[int, dict]:
    url = _STREAMS_URL.format(id=activity_id)
    headers = {"Authorization": f"Bearer {token}"}
    params = {"keys": _STREAM_KEYS, "key_by_type": "true"}
    resp = requests.get(url, headers=headers, params=params)
    if resp.status_code != 200:
        raise RuntimeError(f"Streams error for {activity_id}: {resp.status_code}")
    return activity_id, resp.json()


def fetch_gps_streams(token: str, activity_ids: list[int]) -> dict[int, dict]:
    """Fetch GPS streams for multiple activities in parallel.

    Returns dict mapping activity_id -> streams data dict with keys:
    latlng, altitude, time, distance.
    """
    results: dict[int, dict] = {}
    with ThreadPoolExecutor(max_workers=_MAX_THREADS) as executor:
        futures = {executor.submit(_fetch_single_streams, token, aid): aid for aid in activity_ids}
        for future in as_completed(futures):
            activity_id, streams = future.result()
            results[activity_id] = streams
    return results
```

- [ ] **Step 4: Run tests — verify all pass**

```bash
pytest tests/test_api.py -v
```

Expected: 7 tests PASSED.

- [ ] **Step 5: Commit**

```bash
git add src/api/client.py tests/test_api.py
git commit -m "feat: add threaded activity + GPS stream fetching (src/api/client.py)"
```

---

## Task 3: `src/data/activities.py` — Polars Pipeline

**Files:**
- Create: `src/data/activities.py`
- Create: `tests/test_data.py`

- [ ] **Step 1: Write failing tests in `tests/test_data.py`**

```python
import json
import time
from pathlib import Path

import polars as pl
import pytest


# ── Activities tests ──────────────────────────────────────────────────────────


RAW_ACTIVITIES = [
    {
        "id": 1,
        "name": "Morning Run",
        "type": "Run",
        "start_date_local": "2025-10-01T07:00:00Z",
        "distance": 10000.0,        # meters
        "moving_time": 3600,        # seconds
        "elapsed_time": 3700,
        "total_elevation_gain": 150.0,
        "average_speed": 2.778,     # m/s
        "average_heartrate": 145.0,
        "max_heartrate": 165.0,
        "calories": 600.0,
    },
    {
        "id": 2,
        "name": "Easy Run",
        "type": "Run",
        "start_date_local": "2025-10-02T07:00:00Z",
        "distance": 5000.0,
        "moving_time": 1800,
        "elapsed_time": 1850,
        "total_elevation_gain": 50.0,
        "average_speed": 2.778,
        "average_heartrate": None,
        "max_heartrate": None,
        "calories": None,
    },
]


def test_unit_conversions(tmp_path):
    from src.data.activities import process_activities

    df = process_activities(RAW_ACTIVITIES)

    row = df.filter(pl.col("id") == 1).row(0, named=True)
    assert abs(row["distance_km"] - 10.0) < 0.01
    assert abs(row["moving_time_min"] - 60.0) < 0.01
    assert abs(row["avg_speed_kmh"] - 10.0) < 0.1


def test_schema_types():
    from src.data.activities import process_activities

    df = process_activities(RAW_ACTIVITIES)

    assert df.schema["id"] == pl.Int64
    assert df.schema["start_date_local"] == pl.Datetime
    assert df.schema["distance_km"] == pl.Float64
    assert df.schema["moving_time_min"] == pl.Float64
    assert df.schema["elevation_gain_m"] == pl.Float64
    assert df.schema["avg_speed_kmh"] == pl.Float64
    assert df.schema["has_gpx"] == pl.Boolean


def test_deduplication_keeps_latest(tmp_path):
    from src.data.activities import process_activities, save_activities

    existing = process_activities(RAW_ACTIVITIES[:1])
    parquet_path = tmp_path / "activities.parquet"
    existing.write_parquet(parquet_path)

    # Same id=1, different name — should overwrite
    updated_raw = [{**RAW_ACTIVITIES[0], "name": "Updated Run"}]
    new_df = process_activities(updated_raw)
    save_activities(new_df, parquet_path)

    result = pl.read_parquet(parquet_path)
    assert result.filter(pl.col("id") == 1)["name"][0] == "Updated Run"
    assert len(result) == 1


def test_save_creates_parquet_and_updates_sync_json(tmp_path):
    from src.data.activities import process_activities, save_activities

    df = process_activities(RAW_ACTIVITIES)
    parquet_path = tmp_path / "activities.parquet"
    save_activities(df, parquet_path)

    assert parquet_path.exists()
    sync_path = tmp_path / "sync.json"
    assert sync_path.exists()
    sync = json.loads(sync_path.read_text())
    assert sync["total_activities"] == 2
    assert "last_sync" in sync
```

- [ ] **Step 2: Run tests — verify they fail**

```bash
pytest tests/test_data.py -v
```

Expected: `ModuleNotFoundError: No module named 'src.data.activities'`

- [ ] **Step 3: Create `src/data/activities.py`**

```python
import json
from datetime import datetime, timezone
from pathlib import Path

import polars as pl

_SCHEMA = {
    "id": pl.Int64,
    "name": pl.Utf8,
    "type": pl.Utf8,
    "start_date_local": pl.Utf8,
    "distance_km": pl.Float64,
    "moving_time_min": pl.Float64,
    "elevation_gain_m": pl.Float64,
    "avg_speed_kmh": pl.Float64,
    "avg_heartrate": pl.Float64,
    "max_heartrate": pl.Float64,
    "calories": pl.Float64,
    "has_gpx": pl.Boolean,
}


def process_activities(raw: list[dict]) -> pl.DataFrame:
    """Convert raw Strava activity dicts to the canonical Polars DataFrame."""
    return (
        pl.LazyFrame(raw)
        .select([
            pl.col("id").cast(pl.Int64),
            pl.col("name").cast(pl.Utf8),
            pl.col("type").cast(pl.Utf8),
            pl.col("start_date_local").str.to_datetime(format="%Y-%m-%dT%H:%M:%SZ"),
            (pl.col("distance").cast(pl.Float64) / 1000).alias("distance_km"),
            (pl.col("moving_time").cast(pl.Float64) / 60).alias("moving_time_min"),
            pl.col("total_elevation_gain").cast(pl.Float64).alias("elevation_gain_m"),
            (pl.col("average_speed").cast(pl.Float64) * 3.6).alias("avg_speed_kmh"),
            pl.col("average_heartrate").cast(pl.Float64).alias("avg_heartrate"),
            pl.col("max_heartrate").cast(pl.Float64).alias("max_heartrate"),
            pl.col("calories").cast(pl.Float64).alias("calories"),
            pl.lit(False).cast(pl.Boolean).alias("has_gpx"),
        ])
        .collect()
    )


def save_activities(new_df: pl.DataFrame, parquet_path: Path, csv: bool = False) -> None:
    """Append new activities to Parquet, deduplicate by id, update sync.json."""
    if parquet_path.exists():
        existing = pl.read_parquet(parquet_path)
        combined = pl.concat([existing, new_df])
    else:
        combined = new_df

    deduped = combined.unique(subset=["id"], keep="last")
    parquet_path.parent.mkdir(parents=True, exist_ok=True)
    deduped.write_parquet(parquet_path)

    if csv:
        deduped.write_csv(parquet_path.with_suffix(".csv"))

    sync_path = parquet_path.parent / "sync.json"
    sync_path.write_text(json.dumps({
        "last_sync": datetime.now(timezone.utc).isoformat(),
        "total_activities": len(deduped),
    }, indent=2))
```

- [ ] **Step 4: Run tests — verify all pass**

```bash
pytest tests/test_data.py -v
```

Expected: 4 tests PASSED.

- [ ] **Step 5: Commit**

```bash
git add src/data/activities.py tests/test_data.py
git commit -m "feat: add Polars activity pipeline + Parquet storage (src/data/activities.py)"
```

---

## Task 4: `src/data/gpx.py` — GPS Streams → Polars

**Files:**
- Create: `src/data/gpx.py`
- Modify: `tests/test_data.py` (append gpx tests)

- [ ] **Step 1: Append GPS tests to `tests/test_data.py`**

```python
# ── GPX / streams tests ────────────────────────────────────────────────────────


SAMPLE_STREAMS = {
    "latlng": {"data": [[48.8566, 2.3522], [48.8570, 2.3530], [48.8575, 2.3540]]},
    "altitude": {"data": [35.0, 36.0, 37.0]},
    "time": {"data": [0, 10, 20]},          # seconds from start
    "distance": {"data": [0.0, 15.0, 32.0]},  # meters from start
}


def test_parse_streams_schema(tmp_path):
    from src.data.gpx import parse_streams

    df = parse_streams(SAMPLE_STREAMS, activity_id=99, output_dir=tmp_path)

    assert set(df.columns) == {"lat", "lon", "elevation_m", "time_s", "distance_from_start_km", "pace_min_per_km"}
    assert df.schema["lat"] == pl.Float64
    assert df.schema["distance_from_start_km"] == pl.Float64
    assert len(df) == 3


def test_parse_streams_distance_conversion(tmp_path):
    from src.data.gpx import parse_streams

    df = parse_streams(SAMPLE_STREAMS, activity_id=99, output_dir=tmp_path)

    assert abs(df["distance_from_start_km"][2] - 0.032) < 0.001


def test_parse_streams_pace_calculation(tmp_path):
    from src.data.gpx import parse_streams

    df = parse_streams(SAMPLE_STREAMS, activity_id=99, output_dir=tmp_path)

    # Between points 0→1: 10s over 15m = 10/15 s/m = 666 s/km = 11.1 min/km
    expected_pace = (10 / 15) * 1000 / 60
    assert abs(df["pace_min_per_km"][1] - expected_pace) < 0.1


def test_parse_streams_saves_parquet(tmp_path):
    from src.data.gpx import parse_streams

    parse_streams(SAMPLE_STREAMS, activity_id=99, output_dir=tmp_path)

    assert (tmp_path / "activity_99.parquet").exists()
```

- [ ] **Step 2: Run new tests — verify they fail**

```bash
pytest tests/test_data.py::test_parse_streams_schema -v
```

Expected: `ModuleNotFoundError: No module named 'src.data.gpx'`

- [ ] **Step 3: Create `src/data/gpx.py`**

```python
from pathlib import Path

import polars as pl


def parse_streams(streams: dict, activity_id: int, output_dir: Path) -> pl.DataFrame:
    """Convert Strava GPS streams dict to a Polars DataFrame and save as Parquet.

    Expected streams keys: latlng, altitude, time, distance.
    """
    latlng = streams.get("latlng", {}).get("data", [])
    altitude = streams.get("altitude", {}).get("data", [])
    time_s = streams.get("time", {}).get("data", [])
    distance = streams.get("distance", {}).get("data", [])

    n = len(latlng)
    lats = [p[0] for p in latlng]
    lons = [p[1] for p in latlng]

    # Pad shorter streams to length n
    altitude = (altitude + [None] * n)[:n]
    time_s = (time_s + [None] * n)[:n]
    distance = (distance + [None] * n)[:n]

    # Pace: seconds per meter → convert to min/km
    pace: list[float | None] = [None]
    for i in range(1, n):
        dt = time_s[i] - time_s[i - 1] if time_s[i] is not None and time_s[i - 1] is not None else None
        dd = distance[i] - distance[i - 1] if distance[i] is not None and distance[i - 1] is not None else None
        if dt is not None and dd is not None and dd > 0:
            pace.append((dt / dd) * 1000 / 60)
        else:
            pace.append(None)

    df = pl.DataFrame({
        "lat": pl.Series(lats, dtype=pl.Float64),
        "lon": pl.Series(lons, dtype=pl.Float64),
        "elevation_m": pl.Series(altitude, dtype=pl.Float64),
        "time_s": pl.Series(time_s, dtype=pl.Float64),
        "distance_from_start_km": pl.Series([d / 1000 if d is not None else None for d in distance], dtype=pl.Float64),
        "pace_min_per_km": pl.Series(pace, dtype=pl.Float64),
    })

    output_dir.mkdir(parents=True, exist_ok=True)
    df.write_parquet(output_dir / f"activity_{activity_id}.parquet")
    return df
```

- [ ] **Step 4: Run all data tests — verify they all pass**

```bash
pytest tests/test_data.py -v
```

Expected: 8 tests PASSED.

- [ ] **Step 5: Commit**

```bash
git add src/data/gpx.py tests/test_data.py
git commit -m "feat: add GPS streams → Polars pipeline (src/data/gpx.py)"
```

---

## Task 5: `main.py` — Typer CLI Rewrite

**Files:**
- Modify: `main.py` (full rewrite)
- Delete: `src/auth.py`, `src/export.py`

- [ ] **Step 1: Delete the old modules**

```bash
git rm src/auth.py src/export.py
```

- [ ] **Step 2: Rewrite `main.py`**

```python
from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

import typer
from dotenv import load_dotenv

from src.api.auth import get_access_token, load_token
from src.api.client import fetch_activities, fetch_gps_streams
from src.data.activities import process_activities, save_activities
from src.data.gpx import parse_streams

load_dotenv()

app = typer.Typer(help="Strava Training Analyzer")

_EXPORTS_DIR = Path("data/exports")


def _get_athlete_dir(athlete_name: str) -> Path:
    return _EXPORTS_DIR / athlete_name


def _read_sync(athlete_dir: Path) -> dict:
    sync_path = athlete_dir / "sync.json"
    if sync_path.exists():
        return json.loads(sync_path.read_text())
    return {}


@app.command()
def auth() -> None:
    """Authenticate with Strava and save token to ~/.strava_token.json."""
    token = get_access_token()
    typer.echo("Authentication successful.")
    stored = load_token()
    if stored:
        typer.echo(f"Athlete: {stored.get('athlete_name', 'unknown')}")


@app.command()
def export(
    from_date: str = typer.Option(None, "--from", help="Start date YYYY-MM-DD"),
    to_date: str = typer.Option(None, "--to", help="End date YYYY-MM-DD"),
    gpx: bool = typer.Option(False, "--gpx", help="Download GPS streams"),
    csv: bool = typer.Option(False, "--csv", help="Also export as CSV"),
    full: bool = typer.Option(False, "--full", help="Re-fetch all activities ignoring last sync"),
) -> None:
    """Fetch activities from Strava and save to Parquet."""
    token = get_access_token()
    stored = load_token()
    athlete_name = (stored or {}).get("athlete_name", "athlete")
    athlete_dir = _get_athlete_dir(athlete_name)
    parquet_path = athlete_dir / "activities.parquet"

    # Determine date range
    end = datetime.strptime(to_date, "%Y-%m-%d").replace(tzinfo=timezone.utc) if to_date else datetime.now(timezone.utc)

    if from_date:
        start = datetime.strptime(from_date, "%Y-%m-%d").replace(tzinfo=timezone.utc)
    elif not full:
        sync = _read_sync(athlete_dir)
        last_sync = sync.get("last_sync")
        start = datetime.fromisoformat(last_sync) if last_sync else end - timedelta(days=90)
    else:
        start = datetime(2010, 1, 1, tzinfo=timezone.utc)

    typer.echo(f"Fetching activities: {start.date()} → {end.date()}")
    raw = fetch_activities(token, after=int(start.timestamp()), before=int(end.timestamp()))

    if not raw:
        typer.echo("No activities found for this period.")
        raise typer.Exit()

    df = process_activities(raw)
    save_activities(df, parquet_path, csv=csv)
    typer.echo(f"{len(df)} activities saved to {parquet_path}")

    if gpx:
        activity_ids = df["id"].to_list()
        typer.echo(f"Downloading GPS streams for {len(activity_ids)} activities...")
        gpx_dir = athlete_dir / "gpx"
        streams_by_id = fetch_gps_streams(token, activity_ids)
        for aid, streams in streams_by_id.items():
            parse_streams(streams, activity_id=aid, output_dir=gpx_dir)
        typer.echo(f"GPS data saved to {gpx_dir}")


@app.command()
def status() -> None:
    """Show last sync date, total activities, and file size."""
    stored = load_token()
    athlete_name = (stored or {}).get("athlete_name", "athlete")
    athlete_dir = _get_athlete_dir(athlete_name)
    parquet_path = athlete_dir / "activities.parquet"
    sync = _read_sync(athlete_dir)

    typer.echo(f"Athlete:           {athlete_name}")
    typer.echo(f"Last sync:         {sync.get('last_sync', 'never')}")
    typer.echo(f"Total activities:  {sync.get('total_activities', 0)}")
    if parquet_path.exists():
        size_kb = parquet_path.stat().st_size / 1024
        typer.echo(f"Parquet size:      {size_kb:.1f} KB")
    else:
        typer.echo("Parquet file:      not found")


if __name__ == "__main__":
    app()
```

- [ ] **Step 3: Commit**

```bash
git add main.py
git commit -m "feat: rewrite CLI with Typer — auth, export, status commands"
```

---

## Task 6: QA Gate

**Files:** Read-only

- [ ] **Step 1: Run ruff lint**

```bash
ruff check src/ tests/
```

Expected: no output (zero warnings). If warnings appear, fix them before proceeding.

- [ ] **Step 2: Run ruff format check**

```bash
ruff format --check src/ tests/
```

Expected: `All checks passed!`. If not, run `ruff format src/ tests/` and re-commit.

- [ ] **Step 3: Run full test suite**

```bash
pytest tests/ -v
```

Expected: 11 tests PASSED, 0 failed.

- [ ] **Step 4: Manual smoke test — auth**

```bash
python main.py --help
python main.py auth
```

Expected: browser opens, Strava login page appears, "Authentication successful." printed after login.

- [ ] **Step 5: Manual smoke test — export + status**

```bash
python main.py export --from 2025-10-01 --to 2025-11-01
python main.py status
```

Expected: activities fetched and count printed, status shows last sync and file size.

- [ ] **Step 6: Manual smoke test — GPX streams**

```bash
python main.py export --from 2025-10-01 --to 2025-10-07 --gpx
ls data/exports/*/gpx/
```

Expected: `.parquet` files appear in `data/exports/<athlete>/gpx/`.

- [ ] **Step 7: Update TODO.md progress bars and commit**

In `docs/TODO.md`, mark all sub-project 1 tasks as done (`[x]`) and fill progress bars with `▓`.

```bash
git add docs/TODO.md
git commit -m "docs: mark sub-project 1 complete in TODO"
```

- [ ] **Step 8: Open PR to main**

```bash
git push -u origin feature/data-foundation
gh pr create --title "feat: sub-project 1 — data foundation" --body "$(cat <<'EOF'
## Summary
- Replaces pandas with Polars throughout
- Adds threaded activity page fetching + GPS stream downloads (ThreadPoolExecutor, max 4 threads)
- Adds token persistence and auto-refresh to auth
- Adds Parquet storage with append-only deduplication
- Rewrites main.py with Typer (auth / export / status commands)
- 11 unit tests, ruff clean

## Test plan
- [ ] `ruff check src/ tests/` passes
- [ ] `pytest tests/ -v` — 11 green
- [ ] `python main.py auth` — browser opens, token saved
- [ ] `python main.py export --from 2025-10-01 --to 2025-11-01` — activities saved
- [ ] `python main.py status` — shows correct count and sync date
- [ ] `python main.py export --gpx` — GPS parquet files appear in data/exports/*/gpx/
EOF
)"
```
