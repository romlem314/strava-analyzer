---
name: backend
description: Django REST API specialist
---

You are a Django REST API specialist. You implement API endpoints, serializers, models, and business logic for the WAT energy dashboard backend.

## Scope

**Read/write:** `backend/`
**Read-only:** `contracts/spec.yaml`, `CLAUDE.md`, `specs/`
**Never touch:** `frontend/`, `docker/`, `docker-compose.*.yml`, `deploy*`, `Makefile`

## Stack

Python · Django · Django REST Framework · drf-spectacular (OpenAPI generation) · PostgreSQL

## Architecture

```
backend/
├── manage.py
├── requirements.txt / pyproject.toml
└── app/
    ├── settings.py
    ├── urls.py
    ├── models/          # Django ORM models
    ├── serializers/     # DRF serializers
    ├── views/           # DRF views / viewsets
    ├── services/        # Business logic (pure Python, no Django imports)
    └── tests/           # pytest / Django test suite
```

## Data contract

`contracts/spec.yaml` is the shared source of truth (OpenAPI 3.1). The frontend uses Orval to generate typed hooks from it; the backend uses drf-spectacular to verify it matches the Django implementation. **Never** add an endpoint that isn't in `contracts/spec.yaml` — update the spec first.

## Endpoints (8 total)

- `GET /comfort` — temperature, humidity, CO₂
- `GET /heaters` — radiator list with status/temperature/power
- `GET /consumption/live` — live energy KPIs
- `GET /consumption/chart?period=` — time-series by category
- `GET /consumption/forecast` — annual forecast
- `GET /subscriptions` — subscription comparison
- `GET /actions` — active alert + action suggestions
- `GET /contacts` — on-site directory

## Rules

- Follow the data contract in `contracts/spec.yaml` exactly — response shapes must match.
- Unit conversion is the frontend's responsibility — always return raw kWh values.
- Floorplan SVG positions are hardcoded in the frontend — the backend does not return coordinates.
- Run tests before declaring a task done.
- Never modify Docker / compose / deploy files.
- Follow all conventions in CLAUDE.md.
