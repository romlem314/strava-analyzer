# Sub-project 1: Data Foundation — Design Spec

**Date:** 2026-06-03
**Status:** Approved
**Scope:** Strava API client (threaded), Polars data pipeline, Parquet storage, Typer CLI

---

## 1. Goal

Replace the current fragile, single-threaded, pandas-based data pipeline with a fast, typed, incremental one. The output of this sub-project is the data layer that all future sub-projects (metrics, training plan, dashboard) will read from.

---

## 2. Architecture

```
src/
├── api/
│   ├── auth.py        # OAuth 2.0 + token persistence + auto-refresh
│   └── client.py      # ThreadPoolExecutor — parallel pages + GPX downloads
├── data/
│   ├── activities.py  # Polars: clean, type, convert, write Parquet
│   └── gpx.py         # gpxpy → Polars DataFrame per activity
tests/
├── test_api.py
└── test_data.py
main.py                # Typer CLI: auth, export, status
```

### Data flow

```
main.py (Typer)
    └── auth command   → src/api/auth.py      → ~/.strava_token.json
    └── export command → src/api/client.py    → raw JSON pages (threaded)
                      → src/data/activities.py → activities.parquet
                      → src/api/client.py    → GPX files (threaded, optional)
                      → src/data/gpx.py      → gpx/<id>.parquet
    └── status command → reads sync.json
```

---

## 3. Stack

| Layer | Library | Notes |
|---|---|---|
| CLI | Typer | Type-annotated commands, auto-help |
| HTTP | requests + ThreadPoolExecutor | Parallel page fetches and GPX downloads |
| Data | Polars | Replaces pandas. LazyFrame for processing, collect() at write time only |
| Storage | Parquet (primary) | Fast reads, compressed, typed. CSV via `--csv` flag |
| GPX | gpxpy | Parse raw GPX → per-point DataFrame |
| Config | python-dotenv | `STRAVA_CLIENT_ID`, `STRAVA_CLIENT_SECRET` from `.env` |
| Token | `~/.strava_token.json` | Persisted access + refresh token |
| Lint | ruff | Replaces flake8 + isort + black |
| Test | pytest | Unit tests only, no real API calls |

---

## 4. Module specifications

### `src/api/auth.py`

Responsibilities:
- OAuth 2.0 authorization code flow (open browser, local callback server on port 8000)
- Persist token to `~/.strava_token.json` after first auth
- Auto-refresh when token is expired (Strava tokens expire every 6 hours)
- Expose a single `get_access_token() -> str` function — callers never touch the token file directly

Token file schema:
```json
{
  "access_token": "...",
  "refresh_token": "...",
  "expires_at": 1234567890,
  "athlete_id": 12345,
  "athlete_name": "romain_lemaire"
}
```

### `src/api/client.py`

Responsibilities:
- Fetch all activity pages in parallel using `ThreadPoolExecutor`
- Incremental: read `data/exports/<athlete>/sync.json`, only fetch activities after `last_sync`
- Download GPX files in parallel when `--gpx` flag is set
- Return raw list of activity dicts (no processing here — data layer handles that)

Key design:
- Max 4 threads (Strava rate limit: 100 requests/15min, 1000/day)
- Each thread fetches one page (200 activities/page)
- GPX downloads: one thread per activity, same 4-thread limit

### `src/data/activities.py`

Responsibilities:
- Receive raw activity dicts from client
- Cast and rename columns to final schema (see Section 5)
- Unit conversions: m → km, s → min, m/s → km/h
- Write to `data/exports/<athlete>/activities.parquet` (append-only, deduplicate by `id`)
- Optionally write CSV with `--csv` flag
- Update `sync.json` with new `last_sync` timestamp and `total_activities` count

Uses Polars LazyFrame throughout. `.collect()` only called at write time.

### `src/data/gpx.py`

Responsibilities:
- Parse a GPX file with `gpxpy`
- Extract per-track-point: `lat`, `lon`, `elevation_m`, `time`, `distance_from_start_km`, `pace_min_per_km`
- Return a Polars DataFrame
- Save as `data/exports/<athlete>/gpx/<activity_id>.parquet`

### `main.py` — Typer CLI

```
python main.py auth
    Opens browser for OAuth. Saves token to ~/.strava_token.json.

python main.py export [OPTIONS]
    --from    TEXT   Start date YYYY-MM-DD (default: last sync date)
    --to      TEXT   End date YYYY-MM-DD (default: today)
    --gpx            Also download GPX files in parallel
    --csv            Also write activities.csv alongside the Parquet
    --full           Ignore sync.json, re-fetch everything

python main.py status
    Shows: athlete name, last sync date, total activities, Parquet file size
```

---

## 5. Storage schema

### `data/exports/<athlete>/activities.parquet`

| Column | Polars type | Source |
|---|---|---|
| `id` | `Int64` | `activity.id` |
| `name` | `Utf8` | `activity.name` |
| `type` | `Utf8` | `activity.type` |
| `start_date_local` | `Datetime` | `activity.start_date_local` |
| `distance_km` | `Float64` | `distance / 1000` |
| `moving_time_min` | `Float64` | `moving_time / 60` |
| `elevation_gain_m` | `Float64` | `total_elevation_gain` |
| `avg_speed_kmh` | `Float64` | `average_speed * 3.6` |
| `avg_heartrate` | `Float64` | nullable |
| `max_heartrate` | `Float64` | nullable |
| `calories` | `Float64` | nullable |
| `has_gpx` | `Boolean` | set to `true` after GPX download |

### `data/exports/<athlete>/sync.json`

```json
{
  "last_sync": "2026-06-03T22:00:00",
  "total_activities": 312
}
```

### `data/exports/<athlete>/gpx/<activity_id>.parquet`

| Column | Polars type |
|---|---|
| `lat` | `Float64` |
| `lon` | `Float64` |
| `elevation_m` | `Float64` |
| `time` | `Datetime` |
| `distance_from_start_km` | `Float64` |
| `pace_min_per_km` | `Float64` |

---

## 6. Testing strategy

No real API calls in tests. Mock HTTP at the `requests` level.

### `tests/test_api.py`
- Threaded page fetching assembles pages in the correct order
- Token refresh triggers when `expires_at` is in the past
- GPX downloads are dispatched to the thread pool (not called sequentially)

### `tests/test_data.py`
- Unit conversions produce correct values (m → km, s → min, m/s → km/h)
- Incremental sync skips activities already in Parquet (deduplication by `id`)
- Schema types match expected Polars types after processing
- GPX parsing produces correct `distance_from_start_km` and `pace_min_per_km` columns

---

## 7. QA gate

A task is not done until all three pass:

```bash
ruff check src/ tests/    # zero warnings
ruff format --check src/ tests/
pytest tests/ -v          # all green
```

Plus a manual end-to-end test:
```bash
python main.py auth
python main.py export --gpx
python main.py status
```

---

## 8. Out of scope

The following are explicitly deferred to later sub-projects:

- Training load calculations (CTL/ATL/TSB) → Sub-project 2
- Athlete profile and goals → Sub-project 2
- Training plan generation → Sub-project 3
- Web dashboard → Sub-project 4
- Google Calendar export → Sub-project 5
- Injury prevention logic → Sub-project 6
- Multi-athlete support (Jo's credentials) → Sub-project 2
