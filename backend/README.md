# AI Travel Planner — Backend

FastAPI backend for the AI Travel Planner multi-agent platform.

> **Sprint 1.1 status:** foundation only. No authentication, database models,
> business endpoints, or AI/agent logic yet — just a runnable, well-structured
> base with tooling and migration support configured.

## Tech stack

- **FastAPI** — async web framework
- **Poetry** — dependency management
- **SQLAlchemy 2 (async)** + **asyncpg** — persistence foundation
- **Alembic** — database migrations
- **Pydantic v2** + **pydantic-settings** — validation & configuration
- **Ruff** / **Black** / **Mypy** — lint, format, type-check
- **Pytest** — testing

## Project structure

```
backend/
├── app/
│   ├── main.py            # App factory + ASGI entrypoint
│   ├── core/              # Config (settings) and structured logging
│   ├── api/               # Routers (health + versioned v1 aggregator)
│   ├── db/                # Declarative base + async session (no models yet)
│   ├── models/            # ORM models        (empty — later sprints)
│   ├── schemas/           # Pydantic schemas  (empty — later sprints)
│   ├── services/          # Business logic     (empty — later sprints)
│   └── repositories/      # Data access        (empty — later sprints)
├── alembic/               # Migration environment (no migrations yet)
├── tests/                 # Test suite (health smoke test)
├── pyproject.toml         # Dependencies + tool config
└── Dockerfile
```

## Setup

```bash
# From the backend/ directory
poetry install                 # install dependencies into a virtualenv
cp .env.example .env           # create local env file (edit as needed)
poetry run uvicorn app.main:app --reload --port 8000
```

Visit http://localhost:8000/health — should return `{"status": "ok", ...}`.
Interactive API docs: http://localhost:8000/docs

## Common commands

```bash
poetry run pytest              # run tests
poetry run ruff check .        # lint
poetry run black .             # format
poetry run mypy app            # type-check
poetry run alembic upgrade head  # apply migrations (none exist yet)
```
