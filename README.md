# AI Travel Planner

A production-quality, AI-powered **multi-agent travel planning platform**. It
acts like an experienced travel consultant — understanding goals, preferences,
constraints, and budget, then generating personalized, **explainable**
itineraries through a team of collaborating AI agents.

> **Status:** 🚧 Early development. **Sprint 1.1 (Repository Initialization)**
> is complete — this repo currently contains the engineering foundation only.
> No authentication, AI/agent logic, or product features are implemented yet.

---

## Vision

Replace fragmented, multi-tab trip research with a single intelligent advisor
that personalizes recommendations, explains its reasoning, uses real-world
travel data, and learns the traveler's preferences over time. See
[`docs/engineering-playbook/PRODUCT_CHARTER.md`](docs/engineering-playbook/PRODUCT_CHARTER.md).

## Architecture (target)

A layered backend orchestrates a LangGraph supervisor and specialist agents
(destination, itinerary, budget, food & stay, etc.) with explainability,
real-time monitoring, and analytics. Visual references:

- [System architecture](docs/diagrams/multi_agent_travel_planner_architecture.png)
- [LangGraph agent workflow](docs/diagrams/langgraph_agent_workflow.png)
- [Request → response data flow](docs/diagrams/data_flow_request_to_response.png)
- [Product differentiators](docs/diagrams/ten_differentiators_architecture.png)

```
Presentation (Next.js)
        ↓
API (FastAPI)  →  Service  →  Repository  →  Database (PostgreSQL)
        ↓
AI orchestration (LangGraph + Gemini + vector DB)   [later sprints]
```

## Technology stack

**Frontend:** Next.js 16 (App Router) · React 19 · TypeScript · Tailwind CSS v4 ·
shadcn/ui · Framer Motion · Zustand · ESLint · Prettier
**Backend:** FastAPI · Python 3.11 · Poetry · SQLAlchemy 2 (async) · Alembic ·
Pydantic v2 · Ruff · Black · Mypy · Pytest
**Data:** PostgreSQL 16 · Redis 7
**Infra:** Docker · docker compose · GitHub Actions CI
**AI:** LangGraph · Gemini · Pinecone (vector memory) · Amadeus · OpenStreetMap / positionstack · OpenWeather

## Repository structure

```
.
├── frontend/         Next.js application
├── backend/          FastAPI application
├── docs/
│   ├── engineering-playbook/   Master guide, charter, sprints
│   └── diagrams/               Architecture & workflow diagrams
├── docker/           Shared Docker assets (future)
├── scripts/          Dev / automation scripts
├── infrastructure/   Deployment & infra config (future)
├── assets/           Shared project assets
├── .github/          CI workflows
├── docker-compose.yml
├── AI_CONTEXT.md · PROJECT_STATE.md · ARCHITECTURE_DECISIONS.md
└── DEVELOPMENT_JOURNAL.md · TECH_DEBT.md
```

## Getting started

### Prerequisites

Node 22+, Python 3.11+, Poetry, and Docker (for the full stack).

### Option A — Run the full stack with Docker

```bash
cp .env.example .env          # edit secrets before any real use
docker compose up --build
```

- Frontend → http://localhost:3000
- Backend  → http://localhost:8000  (health: `/health`, docs: `/docs`)

### Option B — Run services individually

**Backend**
```bash
cd backend
poetry install
cp .env.example .env
poetry run uvicorn app.main:app --reload --port 8000
```

**Frontend**
```bash
cd frontend
npm install
cp .env.example .env.local
npm run dev
```

## Development workflow

This project follows the engineering standards in
[`docs/engineering-playbook/00_Master_Claude_Code_Guide.md`](docs/engineering-playbook/00_Master_Claude_Code_Guide.md):
**Understand → Plan → Implement → Verify → Document**, with approval gates
between sprints.

Quality gates (enforced in CI):

```bash
# Backend
cd backend && poetry run ruff check . && poetry run black --check . && poetry run pytest

# Frontend
cd frontend && npm run lint && npm run typecheck && npm run format:check && npm run build
```

## Documentation

- **Engineering guide:** `docs/engineering-playbook/00_Master_Claude_Code_Guide.md`
- **Product charter:** `docs/engineering-playbook/PRODUCT_CHARTER.md`
- **Living context:** `AI_CONTEXT.md`, `PROJECT_STATE.md`, `ARCHITECTURE_DECISIONS.md`,
  `DEVELOPMENT_JOURNAL.md`, `TECH_DEBT.md`

## License

Proprietary — portfolio / learning project (license TBD).

