# CLAUDE.md

> **Behavioral guidelines** (Think Before Coding / Simplicity First / Surgical Changes) live in `~/.claude/CLAUDE.md`. This file holds only project-specific instructions.

## Project

**Strava Analyzer** — AI-powered running coach. Ingests Strava data, builds an athlete profile, generates adaptive training programs, and delivers daily analysis. See `docs/OVERVIEW.md` for the full vision and `docs/scientific_evidence/` for the research base.

## Team Agents

For larger tasks, use specialized agent teammates. Definitions live in `.claude/agents/`.

| Agent | Purpose |
|---|---|
| `api` | Strava OAuth, token persistence, threaded activity + GPX fetching (`src/api/`) |
| `data` | Polars pipeline, Parquet storage, metrics, training load calculations (`src/data/`) |
| `viz` | Charts and maps — library chosen per case (`src/viz/`, `vizuals/`) |
| `qa` | Verification — `ruff` + `pytest` + manual end-to-end |

### Workflow

| Task type | Sequence |
|---|---|
| Auth / API change | api → qa |
| Data processing change | data → qa |
| New visualization | viz → qa |
| New metric / analysis | data → viz → qa |
| Full pipeline change | api → data → viz → qa |

**Always spawn qa last.** No task is complete without QA verification.

## Stack

Python 3.11+ · Typer (CLI) · requests (HTTP) · `concurrent.futures.ThreadPoolExecutor` (parallel fetching) · Polars (data processing, replaces pandas) · Parquet (primary storage) · gpxpy (GPX parsing) · python-dotenv (config) · ruff (lint + format) · pytest (tests)

## Repo Structure

```
strava-analyzer/
├── main.py                      # Typer CLI — auth, export, status commands
├── requirements.txt
├── .env                         # GITIGNORED — STRAVA_CLIENT_ID, STRAVA_CLIENT_SECRET
├── .env.example                 # Committed template
├── config/
│   └── credentials.py           # GITIGNORED — fallback for local dev only
├── src/
│   ├── api/
│   │   ├── auth.py              # OAuth 2.0 + token persistence + auto-refresh
│   │   └── client.py            # Threaded activity + GPX fetcher
│   ├── data/
│   │   ├── activities.py        # Polars processing + Parquet export
│   │   └── gpx.py               # GPX parsing → Polars DataFrame
│   └── viz/                     # Charts and maps — library chosen per case
├── data/
│   └── exports/
│       └── <athlete>/
│           ├── activities.parquet
│           ├── gpx/
│           └── sync.json
├── docs/
│   ├── OVERVIEW.md
│   ├── TODO.md
│   ├── scientific_evidence/     # Research base for the training plan engine
│   └── superpowers/specs/       # Design specs per sub-project
├── vizuals/                     # Generated chart/map output files
└── tests/
    ├── test_api.py
    └── test_data.py
```

## Python Conventions

- **Types everywhere** — all function signatures fully typed, no `Any`
- **No bare `except`** — always catch specific exceptions
- **Naming**: `snake_case` for functions/variables, `PascalCase` for classes, `UPPER_CASE` for constants
- **Imports**: stdlib → third-party → internal, each group separated by a blank line
- **No commented-out code** committed
- **No `print()` in library code** — only in CLI entry points (`main.py`)
- Max one responsibility per module. If a file exceeds ~200 lines, split it.

## Polars Conventions

- Use `LazyFrame` for all processing — call `.collect()` only at write time
- Never use `pandas` — Polars only
- Prefer method chaining over intermediate variables
- Use `.pipe()` for multi-step transformations
- Schema must be explicit at read time — never rely on inferred types for stored data

```python
# Correct pattern
df = (
    pl.scan_parquet("activities.parquet")
    .filter(pl.col("type") == "Run")
    .with_columns([
        (pl.col("distance") / 1000).alias("distance_km"),
        (pl.col("moving_time") / 60).alias("moving_time_min"),
    ])
    .collect()
)
```

## Typer CLI Conventions

- One `@app.command()` per action in `main.py`
- Use `typer.Option` with help strings for all options
- Validate inputs early — fail fast with a clear message
- Never mix business logic into CLI commands — delegate to `src/`

```python
@app.command()
def export(
    from_date: str = typer.Option(None, "--from", help="Start date YYYY-MM-DD"),
    to_date: str = typer.Option(None, "--to", help="End date YYYY-MM-DD"),
    gpx: bool = typer.Option(False, "--gpx", help="Download GPX files"),
    csv: bool = typer.Option(False, "--csv", help="Also export as CSV"),
    full: bool = typer.Option(False, "--full", help="Re-fetch all activities"),
):
    ...
```

## Data Storage Conventions

- **Parquet is the primary format** — fast, typed, compressed
- **Append-only** — new data is merged into existing Parquet, deduplicated by `id`
- **`sync.json`** tracks last sync timestamp and total activity count
- CSV is an optional export only — never the source of truth
- Token stored in `~/.strava_token.json` — never committed

## Threading Conventions

- Threading lives **only in `src/api/client.py`** — data and viz layers are single-threaded
- Max 4 threads (respects Strava rate limit: 100 req/15 min)
- Use `concurrent.futures.ThreadPoolExecutor` — not `threading.Thread` directly

## Scientific Evidence

Training plan logic must be grounded in the research in `docs/scientific_evidence/`. Key principles:
- **80% of training volume at easy pace** (Seiler polarized model)
- **ACWR 0.8–1.3** is the safe zone for load management
- **VDOT** from a recent race gives personalized training paces
- **Periodize** around the goal race: Base → Build → Specific → Taper
- **Sleep ≥ 8h** is a first-class training variable

## Git Workflow

- **Never commit directly to `main`** — always create a feature branch first
- Branch naming: `feature/<topic>`, `fix/<topic>`, `docs/<topic>`, `chore/<topic>`
- One branch per logical unit of work (one sub-project, one feature, one fix)
- After work is done and QA passes, open a PR to `main` — do not push directly
- Exception: only push to `main` if the user explicitly says so in the current message

```bash
git checkout -b feature/data-foundation   # start work
# ... commits ...
gh pr create --title "..." --body "..."   # propose PR when done
```

## QA Gate

A task is not done until all three pass:

```bash
ruff check src/ tests/    # zero warnings
ruff format --check src/ tests/
pytest tests/ -v          # all green
```

Plus a manual end-to-end check relevant to the change (e.g. `python main.py export` after touching the API layer).
