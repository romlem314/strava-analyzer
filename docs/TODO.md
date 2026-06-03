# TODO — Sub-project 1: Data Foundation

## Progress

**Overall**
```
▓▓▓▓▓▓▓▓▓░░░░░░░░░░░  46%  (13 / 28)
```

| Section | Bar | Done |
|---|---|---|
| Setup                  | `▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓` | 4 / 4 |
| src/api/auth.py        | `▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓` | 4 / 4 |
| src/api/client.py      | `▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓` | 4 / 4 |
| src/data/activities.py | `░░░░░░░░░░░░░░░░░░░░` | 0 / 5 |
| src/data/gpx.py        | `░░░░░░░░░░░░░░░░░░░░` | 0 / 3 |
| main.py                | `░░░░░░░░░░░░░░░░░░░░` | 0 / 3 |
| Tests                  | `▓▓▓▓▓▓▓▓▓▓░░░░░░░░░░` | 1 / 2 |
| QA                     | `░░░░░░░░░░░░░░░░░░░░` | 0 / 3 |

> Each bar is 20 chars — `▓` = done, `░` = remaining. Update as tasks are ticked off.

---

## In progress

- [x] Write implementation plan (writing-plans skill)

## Sub-project 1 tasks

### Setup
- [x] Add `gpxpy`, `typer`, `polars` to `requirements.txt`, remove `pandas`
- [x] Add `ruff` and `pytest` to dev dependencies
- [x] Create `.env.example` with `STRAVA_CLIENT_ID` and `STRAVA_CLIENT_SECRET`
- [x] Create `docs/` and `tests/` directories

### src/api/auth.py
- [x] Migrate existing `StravaAuth` class from `src/auth.py`
- [x] Add token persistence to `~/.strava_token.json`
- [x] Add token refresh logic (Strava tokens expire every 6 hours)
- [x] Remove hardcoded credentials from `config/credentials.py` → use `.env`

### src/api/client.py
- [x] Threaded activity page fetching with `ThreadPoolExecutor`
- [x] Incremental fetch — read `sync.json`, only fetch after `last_sync`
- [x] Parallel GPX download (one thread per activity)
- [x] Full re-fetch with `--full` flag

### src/data/activities.py
- [ ] Replace pandas with Polars
- [ ] Unit conversions: m → km, s → min, m/s → km/h
- [ ] Write to Parquet (primary) and optionally CSV (`--csv` flag)
- [ ] Append-only — merge new activities into existing Parquet file
- [ ] Update `sync.json` after successful write

### src/data/gpx.py
- [ ] Parse GPS streams → Polars DataFrame
- [ ] Extract: distance, elevation, pace per point
- [ ] Save per-activity Parquet alongside the raw data

### main.py (Typer CLI)
- [ ] `auth` command — OAuth flow
- [ ] `export` command — fetch + process + store (options: `--from`, `--to`, `--gpx`, `--csv`, `--full`)
- [ ] `status` command — show last sync date + total activity count

### Tests
- [x] `tests/test_api.py` — mock HTTP, verify threading, token refresh (7 tests)
- [ ] `tests/test_data.py` — unit conversions, schema, incremental sync logic

### QA
- [ ] `ruff check src/ tests/` passes with zero warnings
- [ ] `pytest tests/ -v` passes
- [ ] Manual end-to-end test: `python main.py auth` + `python main.py export`

## Future sub-projects

- [ ] Sub-project 2: Athlete Profile + Metrics
- [ ] Sub-project 3: Training Plan Engine
- [ ] Sub-project 4: Web Dashboard
- [ ] Sub-project 5: Integrations (Google Calendar, notifications)
- [ ] Sub-project 6: Injury Prevention Module
