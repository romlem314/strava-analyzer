# TODO — Sub-project 1: Data Foundation

## Progress

**Overall**
```
░░░░░░░░░░░░░░░░░░░░  0%  (0 / 28)
```

| Section | Bar | Done |
|---|---|---|
| Setup | `░░░░░░░░░░░░░░░░░░░░` | 0 / 4 |
| src/api/auth.py | `░░░░░░░░░░░░░░░░░░░░` | 0 / 4 |
| src/api/client.py | `░░░░░░░░░░░░░░░░░░░░` | 0 / 4 |
| src/data/activities.py | `░░░░░░░░░░░░░░░░░░░░` | 0 / 5 |
| src/data/gpx.py | `░░░░░░░░░░░░░░░░░░░░` | 0 / 3 |
| main.py | `░░░░░░░░░░░░░░░░░░░░` | 0 / 3 |
| Tests | `░░░░░░░░░░░░░░░░░░░░` | 0 / 2 |
| QA | `░░░░░░░░░░░░░░░░░░░░` | 0 / 3 |

> Each bar is 20 chars — `▓` = done, `░` = remaining. Update as tasks are ticked off.

---

## In progress

- [ ] Write implementation plan (writing-plans skill)

## Sub-project 1 tasks

### Setup
- [ ] Add `gpxpy`, `typer`, `polars` to `requirements.txt`, remove `pandas`
- [ ] Add `ruff` and `pytest` to dev dependencies
- [ ] Create `.env.example` with `STRAVA_CLIENT_ID` and `STRAVA_CLIENT_SECRET`
- [ ] Create `docs/` and `tests/` directories

### src/api/auth.py
- [ ] Migrate existing `StravaAuth` class from `src/auth.py`
- [ ] Add token persistence to `~/.strava_token.json`
- [ ] Add token refresh logic (Strava tokens expire every 6 hours)
- [ ] Remove hardcoded credentials from `config/credentials.py` → use `.env`

### src/api/client.py
- [ ] Threaded activity page fetching with `ThreadPoolExecutor`
- [ ] Incremental fetch — read `sync.json`, only fetch after `last_sync`
- [ ] Parallel GPX download (one thread per activity)
- [ ] Full re-fetch with `--full` flag

### src/data/activities.py
- [ ] Replace pandas with Polars
- [ ] Unit conversions: m → km, s → min, m/s → km/h
- [ ] Write to Parquet (primary) and optionally CSV (`--csv` flag)
- [ ] Append-only — merge new activities into existing Parquet file
- [ ] Update `sync.json` after successful write

### src/data/gpx.py
- [ ] Parse GPX files with `gpxpy`
- [ ] Extract: distance, elevation, pace per point → Polars DataFrame
- [ ] Save per-activity Parquet alongside the raw GPX

### main.py (Typer CLI)
- [ ] `auth` command — OAuth flow
- [ ] `export` command — fetch + process + store (options: `--from`, `--to`, `--gpx`, `--csv`, `--full`)
- [ ] `status` command — show last sync date + total activity count

### Tests
- [ ] `tests/test_api.py` — mock HTTP, verify threading, token refresh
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
