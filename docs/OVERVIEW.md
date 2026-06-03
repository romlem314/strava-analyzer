# Strava Analyzer — Project Overview

## Vision

An AI-powered running coach that ingests your Strava history, builds a scientific athlete profile, generates adaptive training programs, and delivers daily analysis — exported to a web dashboard and Google Calendar.

## Goals

- **Daily run analysis** — surface key metrics (load, pace, heart rate zones, elevation) after every activity
- **Adaptive training plan** — generated from your Strava history, goals, and fitness level; updated in real-time
- **Injury prevention** — flags overtraining, asymmetries, and high-risk patterns; recommends strength work
- **Multi-output** — web dashboard for visualization, Google Calendar for the training plan, push notifications for daily recommendations
- **Scientific foundation** — training load models (CTL/ATL/TSB), pace/HR zones, periodization — framework chosen once the data tells us what works for this athlete

## Target users

Personal tool for trail runners and marathon runners. Designed around a Strava activity history. Multi-athlete support (athlete profile per user).

## Sub-projects

| # | Name | Status | Description |
|---|---|---|---|
| 1 | **Data Foundation** | 🔵 In design | Strava API (threaded), Polars pipeline, Parquet storage, Typer CLI |
| 2 | **Athlete Profile + Metrics** | ⬜ Not started | Training load, HR/pace zones, weekly summaries, progress tracking |
| 3 | **Training Plan Engine** | ⬜ Not started | Adaptive plan generation based on profile + goals |
| 4 | **Web Dashboard** | ⬜ Not started | Visualize everything (charts, maps, calendar view) |
| 5 | **Integrations** | ⬜ Not started | Google Calendar export, push notifications |
| 6 | **Injury Prevention Module** | ⬜ Not started | Risk flags, strength & mobility recommendations |

## Stack (current)

| Layer | Tool |
|---|---|
| Language | Python 3.11+ |
| CLI | Typer |
| API client | requests + ThreadPoolExecutor |
| Data processing | Polars |
| Storage | Parquet (primary) + CSV (optional) |
| GPX parsing | gpxpy |
| Config | python-dotenv + ~/.strava_token.json |
| Linting | ruff |
| Tests | pytest |

## Repository structure

```
strava-analyzer/
├── main.py                      # Typer CLI entry point
├── requirements.txt
├── .env.example                 # Committed — template for credentials
├── config/
│   └── credentials.py           # Gitignored
├── src/
│   ├── api/
│   │   ├── auth.py              # OAuth + token persistence + refresh
│   │   └── client.py            # Threaded activity + GPX fetcher
│   ├── data/
│   │   ├── activities.py        # Polars processing + Parquet export
│   │   └── gpx.py               # GPX parsing → Polars DataFrame
│   └── viz/                     # Sub-project 4 — placeholder
├── data/
│   └── exports/
│       └── <athlete>/
│           ├── activities.parquet
│           ├── activities.csv   # Optional
│           ├── gpx/
│           └── sync.json
├── docs/
│   ├── OVERVIEW.md              # This file
│   ├── TODO.md                  # Current task list
│   └── superpowers/specs/       # Design specs per sub-project
└── tests/
    ├── test_api.py
    └── test_data.py
```
