# AI_CONTEXT

> Living technical context for the AI Travel Planner. Updated at the end of
> every checkpoint so any contributor (human or AI) can get up to speed quickly.

**Last updated:** 2026-06-30 (Sprint 2.5 Real Travel Providers)

---

## Current technology stack

| Layer | Technology | Notes |
|------|-----------|-------|
| Frontend | Next.js 16 (App Router), React 19, TypeScript 5 | `src/` layout |
| Styling | Tailwind CSS v4, shadcn/ui, Framer Motion | shadcn `base-nova` preset (Base UI primitives) |
| FE state | Zustand 5 | stores in `src/store/` |
| FE tooling | ESLint 9 (flat config), Prettier 3 (+ tailwind plugin) | |
| Backend | FastAPI, Python 3.11 | app-factory pattern |
| BE deps | Poetry 2 | in-project virtualenv |
| Persistence | PostgreSQL 16, SQLAlchemy 2 (async) + asyncpg, Alembic | engine/session wired, **no models yet** |
| Cache | Redis 7 | declared in compose; not yet used in code |
| BE tooling | Ruff, Black, Mypy, Pytest | |
| Containers | Docker + docker compose | per-service Dockerfiles + root compose |
| CI | GitHub Actions | lint/format/type/test/build gates |

## Architecture summary

Monorepo with a clean layered backend (API → service → repository → DB) and a
component-driven frontend. Target product is a multi-agent travel planner
(LangGraph supervisor + specialist agents) — **none of the AI/agent, auth, or
business logic exists yet.** Sprint 1.1 established the foundation only.

See `docs/diagrams/` for the target system architecture, LangGraph workflow,
request→response data flow, and the ten product differentiators.

## Folder structure (top level)

```
frontend/        Next.js app
backend/         FastAPI app
docs/            Engineering playbook, sprints, diagrams + living docs
docker/          Shared Docker assets (future)
scripts/         Dev / automation scripts
infrastructure/  Deployment & infra config (future)
assets/          Shared project assets
.github/         CI workflows
```

## APIs & models

- **External APIs:** none integrated yet (researched in Phase-00).
- **AI models:** none wired yet. Target provider: Gemini (model IDs to be
  validated against current docs when AI work begins).

## Environment variables

Templates: root `.env.example` (compose), `backend/.env.example`,
`frontend/.env.example`. No secrets are committed. Key vars: `DATABASE_URL`,
`REDIS_URL`, `BACKEND_CORS_ORIGINS`, `NEXT_PUBLIC_API_URL`.

## Major design decisions

See `ARCHITECTURE_DECISIONS.md`. **Vector DB is resolved: Pinecone** (live, with
an in-memory fallback) — `integrations/vectorstore/pinecone_store.py`. Geocoding/
maps use **positionstack** (free, no card) when Google is unset; places use
**OpenStreetMap**. The marketing + app UIs were rebuilt into a cinematic,
photography-led experience (background slideshow, passport itinerary, live
multi-agent visualization).

## Backend architecture (Sprint 1.2)

Layered FastAPI app built via a `create_app()` factory:

```
app/
  api/            system diagnostics router (/health, /ready, /version) + v1/ (empty)
  core/
    config/       env-aware Pydantic settings (dev/test/prod)
    middleware/   request-context (id/timing/logging) + security headers + register()
    dependencies/ Annotated DI aliases (SettingsDep, DBSessionDep)
  logging/        structured JSON logging + request-id contextvar
  exceptions/     AppException hierarchy + centralized handlers
  schemas/        standardized APIResponse[T] / ErrorResponse + system schemas
  repositories/   generic async BaseRepository
  services/       BaseService foundation
  db/             declarative base + async session (no models yet)
  models/ agents/ utils/   reserved / helpers
  main.py         application factory + OpenAPI customization
```

Cross-cutting behaviour:
- **Responses:** every endpoint returns `{success, message, data, meta}`.
- **Errors:** centralized handlers → standardized `ErrorResponse`, request-id in
  `meta`, stack traces logged but never exposed.
- **Middleware order** (outer→inner): RequestContext → GZip → TrustedHost → CORS
  → SecurityHeaders → route.
- **Diagnostics:** `/health`, `/ready` (component checks), `/version` at root;
  features go under `/api/v1`.
- Docs (`/docs`, `/redoc`, `/openapi.json`) auto-disabled in production.

Backend deps added: `email-validator` (Pydantic email support).

## Database (Sprint 1.3)

- **PostgreSQL 16** via **async SQLAlchemy 2.0** (asyncpg) with connection
  pooling (`pool_pre_ping`, size 10 / overflow 20, recycle 1800s).
- **Alembic** (async) with a deterministic naming convention; initial migration
  `7d66e5d3c9cb_initial_schema` creates all tables.
- **Base ORM** (`app/db/base.py`) + mixins (`app/db/mixins.py`): `UUIDMixin`
  (UUID PKs), `TimestampMixin`, `SoftDeleteMixin` (prepared), `AuditMixin`
  (prepared, nullable).
- **Models** (`app/models/`): `User`, `UserPreference` (1:1), `Trip` (N per
  user), `Budget` (1:1 per trip), `Conversation` (N per user, optional trip
  link). Money as `Numeric(12,2)`; `planning_status` enum.
- **Readiness** (`/ready`) now runs a real `SELECT 1`; reports `database: error`
  (→ not ready) if Postgres is unreachable.
- Test DB: in-memory **SQLite (aiosqlite)** — portable types keep models valid
  on both. ERD: `docs/diagrams/database_erd.md`.

## Authentication (Sprint 1.4)

- **Password hashing:** Argon2id (`argon2-cffi`) in `app/core/security/password.py`.
- **JWT:** access (15m) + refresh (7d), HS256, claims sub/type/iat/exp/jti
  (`app/core/security/tokens.py`); rotation on refresh; type-checked.
- **AuthService** (`app/services/auth.py`) + `UserRepository`; authz deps
  (current/active/verified/admin) in `app/core/dependencies/auth.py`.
- **Endpoints:** `POST /api/v1/auth/{register,login,refresh,logout}`, `GET/PATCH
  /api/v1/auth/me`. Standard envelope. **Rate-limited** (slowapi): login 5/min,
  register 10/min.
- **User model:** added `is_superuser` (migration `c8fb7b22d8f0`).
- **Auth event logging** by `user_id` only (no PII/secrets).
- **Frontend:** Zustand persisted auth store, API client with auto-refresh,
  premium `/login` `/register` `/dashboard`, `AuthGuard` (protected/guest),
  sonner toasts. Tokens in localStorage (cookie-ready later — see TECH_DEBT).

## Frontend application shell (Sprint 2.1)

- **Providers** (`components/providers.tsx`): next-themes (class, default dark) +
  TanStack Query + Tooltip. Theme toggle in the top bar.
- **Shell** (`(app)` route group): `AppShell` = `AuthGuard(protected)` +
  `AppSidebar` (collapsible rail, ⌘B, tooltips, active highlight) +
  `MobileSidebar` (Framer Motion drawer) + `AppTopbar` (menu, title, search,
  notifications, theme, user menu) + centered `<main>`.
- **Routes:** `/dashboard` (premium), `/ai-planner` (chat + Trip/Agents/Budget
  tabs, empty states), `/trips` (+ `/trips/preview` widget gallery),
  `/itineraries /budget /saved /memory /explore /settings /profile`.
- **Design system** (`components/ui`): shadcn primitives (button, input, label,
  badge, dialog, dropdown-menu, tabs, tooltip, avatar, separator, skeleton,
  scroll-area, sonner) + custom `EmptyState`, `PageHeader`, `StatCard`.
- **Trip widgets** (`components/trip/cards.tsx`): destination/flight/hotel/
  restaurant/activities/budget/timeline/weather — prop-driven, theme-aware.
- **Stores:** `use-ui-store` (sidebar, persisted), plus `use-conversation-store`,
  `use-trip-store`, `use-budget-store` foundations (empty — no mock data).
- App shell uses shadcn **semantic tokens** (light/dark); marketing + auth are
  dark-brand by design.

## Multi-agent foundation (Sprint 2.2)

- **LangGraph** 1.x + **langchain-core**. Orchestration framework only — no
  Gemini/Pinecone/APIs (deterministic placeholders + real execution events).
- **Interface-first agents** (`app/agents/`): `BaseAgent` ABC with the
  `plan/execute/validate/summarize` contract; `run()` shares timing/events/error
  handling. LLM behind an injected `LLMProvider` (`EchoLLMProvider` placeholder).
- **Supervisor** routes (orchestration only, explainable); 9 specialists
  (planner, destination, flight, hotel, restaurant, weather, budget, memory,
  concierge) + registry/factory + normalized `domain.py` schemas.
- **Graph** (`graph.py`): supervisor → parallel `Send` fan-out → synthesize;
  `results` reducer = list concat; failing agents isolated.
- **API:** `POST /api/v1/planner/run`, `GET /api/v1/planner/agents` (auth,
  rate-limited). Returns result + real `ExecutionEvent` stream.
- **Frontend:** AI Planner workspace calls `/planner/run` and renders the real
  execution timeline, per-agent status/summary, and budget breakdown.
- See `docs/diagrams/langgraph_graph.md`, `agent_sequence.md`,
  `agent_execution_flow.md`, `supervisor_decision_tree.md`.

## Gemini + memory (Sprints 2.3 / 2.4)

- **Layered LLM:** agents → `LLMService` → `LLMProvider` → Gemini (`integrations/llm`).
  Structured outputs (Pydantic), token accounting, retries; Echo fallback.
- **Prompt Registry:** `app/prompts/<agent>/vN.md` (metadata) + loader.
- **Tools foundation:** `app/agents/tools/` (flight/hotel/restaurant/weather/
  currency) — interfaces only.
- **Streaming:** SSE `POST /api/v1/planner/stream` (live events); frontend
  consumes via fetch stream (live timeline/agent status). `Content-Encoding:
  identity` keeps it real-time.
- **Memory (2.4):** Embedding layer (`gemini-embedding-001`, 768d, hashing
  fallback) → Vector store (`integrations/vectorstore`: Pinecone + in-memory,
  process singleton) → `MemoryService` (PostgreSQL `memory_records` +
  vectors, per-user namespace). Planner does **retrieve-before / store-after** +
  personalization via `PlanningRequest.memory_context`. Memory API
  (`/api/v1/memory` list/preferences/delete) + frontend Travel Memory page.
- **Deployment:** dedicated `app/core/cors.py` (env-driven, prod-safe).
- Keys: `GEMINI_API_KEY` set (live). `PINECONE_API_KEY` unset → in-memory store.

## Real travel providers (Sprint 2.5)

- **Layered contract:** `Agent → Tool → Provider → External API`. Agents never
  touch a vendor SDK; they call tools via `context.tools` (a `ToolBox` on the
  execution context). Providers are chosen by per-domain factories from env.
- **Integrations** (`app/integrations/<domain>/`): `flights` + `hotels`
  (Amadeus Self-Service, shared OAuth client), `places` (Google Places New **or**
  OpenStreetMap — Overpass + Nominatim, free/keyless/no-card, the default live
  provider when Google is unset), `weather` (OpenWeather), `currency`
  (open.er-api.com — live, keyless), `maps` (Google Geocoding foundation +
  haversine). Each domain = `base.py`
  (interface + normalized models), a live provider, an `offline.py` fallback,
  and `factory.py`.
- **Shared** (`app/integrations/shared/`): typed `ProviderError` hierarchy
  (auth/rate-limit/timeout/unavailable/response), `HttpClient` (timeout +
  backoff retry + status→error mapping), `ProviderCache` (Redis when
  `REDIS_URL` set, else in-process; TTL `PROVIDER_CACHE_TTL_SECONDS`), and the
  shared `AmadeusClient` (token cache reused by flights + hotels).
- **Resilience:** tools wrap a primary + offline provider; `call_with_fallback`
  degrades live→offline on any `ProviderError`. Every normalized result carries
  `source` + `is_live` so the UI labels data **Live** vs **Estimated**. App is
  fully functional with zero keys.
- **Agents updated:** flight/hotel/restaurant/weather/destination(+attractions)/
  budget(+FX conversion) now fetch real data via tools. `PlanningRequest` gained
  `origin` + `currency`.
- **Booking deep-links** (`app/integrations/shared/booking.py`): pure-function
  builders (no network) attached by the tool layer — flights → Google Flights
  (route), hotels → Booking.com (per hotel, affiliate-tagged when
  `BOOKING_AFFILIATE_ID` set), places → Google Maps (by coords when known).
  Metasearch redirect model: the planner shows real options, the external site
  handles payment/ticketing. Works for live *and* offline results.
- **Frontend:** AI Planner **Trip** tab renders flights/stays/dining/attractions/
  weather and a converted budget, each with a Live/Estimated badge, **Book/Map**
  buttons, and graceful empty states. Memory page on TanStack Query.
- **Keys:** `backend/.env.example` documents every provider var; all optional.
  Currency + Pinecone live now; add Amadeus/Google/OpenWeather keys for the rest.
- Diagrams: `provider_architecture`, `tool_execution`, `travel_search_flow`,
  `api_integration_map`.

## Gap resolution (Sprint 2.6)

- **Trip persistence:** `TripRepository`/`TripService` + `POST/GET/DELETE
  /api/v1/trips` create user-owned `Trip` (+ `Budget`) rows from a plan
  (`trips.notes` migration `b1c2d3e4f5a6`); frontend My Trips page lists them and
  the planner has a **Save trip** button.
- **User preferences:** `/api/v1/profile/preferences` (GET/PUT) backed by
  `UserPreference`; wired to the Settings page.
- **Explainable reconciliation + Trip Health Score:** the synthesize node computes
  a deterministic `health` (score + dimensions + plain-language notes) over the
  agents' real outputs; rendered in the planner. No fabricated debate.
- **Honest marketing:** unbuilt landing "differentiators" replaced with real
  capabilities (golden-rule #1).
- **Frontend tests:** Vitest + React Testing Library (`npm test`).
- See `docs/engineering-playbook/GAP_ANALYSIS.md` and ADRs S2.6-01..06.

## Current implementation status

Sprints 1.1–2.5 implemented. Backend: Ruff/Black/Mypy/Pytest green (63 tests);
**live Gemini** + multi-agent graph + streaming + memory + **real travel-provider
layer** (currency live; flights/hotels/places/weather/maps key-activated, all
with offline fallbacks). Frontend: lint/typecheck/build green; streaming AI
workspace renders live trip data + Travel Memory (TanStack Query). **Awaiting
approval.** Frontend tests now present (Vitest + RTL); TD-003 closed.
