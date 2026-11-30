# DEVELOPMENT_JOURNAL

> Narrative log updated after every checkpoint: work completed, problems,
> solutions, lessons, future improvements.

---

## 2026-06-29 — Sprint 1.1: Repository Initialization

### Work completed

- Created monorepo structure and root tooling (`.gitignore`, `.editorconfig`,
  `.env.example`, `docker-compose.yml`, CI workflow, folder READMEs).
- Backend: FastAPI app-factory with settings, structured JSON logging, async
  SQLAlchemy session scaffolding, Alembic (async env, no migrations yet),
  health endpoint, smoke test. Ruff/Black/Mypy/Pytest configured.
- Frontend: Next.js 16 + TS + Tailwind v4 + shadcn/ui + Framer Motion + Zustand,
  ESLint + Prettier, typed env access, site config, UI store, minimal
  foundation page, standalone build for Docker.
- Per-service Dockerfiles + compose stack (postgres, redis, backend, frontend).
- Initialized living docs: AI_CONTEXT, PROJECT_STATE, ARCHITECTURE_DECISIONS,
  TECH_DEBT, this journal, and the root README.

### Problems encountered & solutions

- **Poetry / pnpm not installed** → installed Poetry via pip user-site; chose
  npm for the frontend (pnpm absent).
- **shadcn init flags changed** (`-b` now selects component base, monorepo
  prompt hung the non-interactive run) → reran with `-d --no-monorepo` and an
  absolute `--cwd`.
- **Next 16 config typing** — `eslint`/`typescript` keys are no longer valid in
  `next.config.ts` → removed them (they only restated defaults).
- **Lint/format nits** (import order, `datetime.UTC`, long line) → auto-fixed
  with `ruff --fix` + `black`.

### Lessons learned

- Next 16 / Tailwind v4 / shadcn have meaningful deltas from older references;
  consulting the bundled `node_modules/next/dist/docs/` paid off.
- Background-running the two heavy scaffolds (create-next-app, poetry install)
  in parallel with file authoring saved wall-clock time.

### Future improvements

- Resolve the Pinecone-vs-Qdrant vector DB decision (see TECH_DEBT).
- Add pre-commit hooks to run lint/format locally before CI.

---

## 2026-06-29 — Premium landing page (owner-requested, ahead of schedule)

### Work completed

- Built a cohesive dark "Midnight Aurora" marketing homepage: sticky glass nav
  (responsive mobile menu), hero with an animated product showpiece (agents +
  itinerary + Trip Health Score), bento features, how-it-works, agent showcase,
  stats, testimonials, a validated waitlist CTA, and a rich footer.
- Brand system in `globals.css` (OKLCH tokens, gradient/glass/grid utilities);
  fixed an existing bug where `--font-sans` wasn't wired to Geist.
- Accessibility (skip link, landmarks, focus states, `prefers-reduced-motion`)
  and performance (CSS/SVG visuals, server components) prioritized.
- Verified: ESLint, `tsc`, Prettier, `next build` all green.

### Notes

- This intentionally exceeds Sprint 1.1's "foundation only" constraint at the
  product owner's explicit request. Recorded as a deliberate deviation
  (ADR-S1.2-07).

---

## 2026-06-29 — Sprint 1.2: Backend Foundation

### Work completed

- Restructured the backend into a production-grade layered architecture:
  `core/{config,middleware,dependencies}`, `logging/`, `exceptions/`,
  `schemas/`, `repositories/`, `services/`, `agents/`, `utils/`, versioned API.
- Env-aware Pydantic settings (dev/test/prod) with computed helpers.
- Structured JSON logging with a request-id contextvar + filter; uvicorn routed
  through the same stream.
- Middleware stack (request context/id/timing/logging, security headers, CORS,
  TrustedHost, GZip) with documented ordering.
- Centralized exception handling → standardized `ErrorResponse`; stack traces
  logged, never exposed.
- Standardized `APIResponse[T]` envelope; diagnostics `/health`, `/ready`,
  `/version`; `/api/v1` versioning; customized OpenAPI; docs off in prod.
- Generic `BaseRepository` + `BaseService`; DI aliases.

### Problems encountered & solutions

- **Ruff N818** flagged the `AppException` base name; an inline `noqa` fought
  Black's wrapping, so used a scoped `per-file-ignores` instead.
- **email-validator warning** from FastAPI's OpenAPI contact email → added
  `email-validator` (also needed for upcoming auth).

### Verification

- Ruff ✓, Black ✓, Mypy ✓ (33 files), Pytest ✓ (7 passed).
- Live: `/health` `/ready` `/version` return the standard envelope; 404 returns
  the error envelope with request_id; security + request-id + timing headers
  present; GZip active; structured request logs emitted.

### Future improvements

- Make `/ready` perform real DB/Redis pings once persistence is wired.
- Add pre-commit hooks; expand `BaseRepository` (update/upsert helpers).

---

## 2026-06-29 — Sprint 1.3: Database Foundation

### Work completed

- Async PostgreSQL via SQLAlchemy 2.0 with pooling (`pool_pre_ping`, size/overflow,
  recycle) and a `check_database()` health helper.
- Base ORM with deterministic Alembic naming convention + mixins (`UUIDMixin`,
  `TimestampMixin`, `SoftDeleteMixin`, `AuditMixin`).
- Models: `User`, `UserPreference` (1:1), `Trip` (N), `Budget` (1:1), `Conversation`
  (N, optional trip link), with unique FKs, indexes, enum status, `Numeric` money,
  and cascade rules.
- Alembic `env.py` imports models; **generated + applied** the initial migration
  (`7d66e5d3c9cb`) against a Dockerized Postgres (6 tables incl. `alembic_version`).
- `/ready` now performs a live `SELECT 1` and degrades gracefully if the DB is down.
- Tests (in-memory aiosqlite): table creation, full relationship graph round-trip
  after eviction, and `BaseRepository` CRUD. **10 tests pass.**
- ERD authored at `docs/diagrams/database_erd.md`.

### Problems encountered & solutions

- Autogenerate needs a live DB → started the `postgres` compose service and added
  a gitignored `backend/.env` with `DATABASE_URL`.
- Kept models portable (generic `Uuid`, `JSON`, `Numeric`, SQLAlchemy `Enum`) so
  the same schema runs on SQLite for tests and Postgres at runtime.

### Verification

- Ruff ✓, Black ✓, Mypy ✓ (39 files), Pytest ✓ (10). `alembic current` → head.
- Live `/ready` → `database: ok`.

### Future improvements

- Run migrations + integration tests against Postgres in CI (not just SQLite).
- Add a Redis ping to `/ready` when the cache is used.

---

## 2026-06-30 — Sprint 1.4: Authentication & Identity

### Work completed

- Backend: Argon2id password utils; JWT access/refresh with rotation + type
  checks; `UserRepository`; `AuthService` (register/login/refresh/logout/profile);
  authz deps (current/active/verified/admin); auth API under `/api/v1/auth`;
  slowapi rate limiting; `is_superuser` column (migration `c8fb7b22d8f0`).
- Auth event logging (login/register/refresh) keyed by `user_id` — no PII/secrets.
- Frontend: persisted Zustand auth store; API client with transparent refresh;
  premium `/login` `/register` `/dashboard`; `AuthGuard`; sonner toasts; nav/hero
  CTAs wired to auth.
- Diagrams: `authentication_flow.md`, `jwt_lifecycle.md`.

### Problems encountered & solutions

- PowerShell mangled JSON when piping to `curl.exe` → used `Invoke-RestMethod`
  for live API checks.
- `tsc` flagged stale Next dev route types → authoritative `next build` is clean;
  re-running typecheck after build passes.
- Starlette exception-handler typing for `RateLimitExceeded` → scoped `type: ignore`.

### Verification

- Backend: Ruff/Black/Mypy (49 files)/Pytest (**20**) green. Live flow verified:
  register→login→me→patch→refresh→401→**429** rate limit.
- Frontend: format/lint/typecheck/build green; routes `/login /register /dashboard`.

### Future improvements

- Move tokens to httpOnly cookies + CSRF (TD-006).
- Add server-side token revocation (blacklist via `jti`).

---

## 2026-06-30 — Sprint 2.1: Premium Application Shell

### Work completed

- Providers: next-themes (default dark) + TanStack Query + Tooltip; top-bar theme toggle.
- App shell `(app)` group: AuthGuard(protected) + collapsible animated sidebar
  (⌘B, tooltips, active highlight, mobile drawer) + top bar (menu, section title,
  search affordance, notifications, theme, user menu) + centered content.
- Premium dashboard (welcome hero, stat row, continue-planning, quick actions,
  curated destinations, recent activity) with honest zero-states.
- AI Planner workspace (chat panel + composer + Trip/Agents/Budget tabs) and a
  trip-workspace widget set (8 cards) with a preview gallery.
- Secondary routes (trips/itineraries/budget/saved/memory/explore/settings/profile)
  via a reusable `PlaceholderPage` + premium empty states.
- Stores: ui (persisted) + conversation/trip/budget foundations (no mock data).
- Diagrams: application_shell, frontend_component_tree, navigation_flow.

### Problems encountered & solutions

- Next 16 lint rule `react-hooks/set-state-in-effect` flagged the next-themes
  mount guard → scoped eslint-disable (canonical pattern).
- `next build` failed type-checking on **stale `.next/dev/types`** (old route
  structure) → excluded `.next/dev` from tsconfig; clean rebuild passes.
- Base UI `TooltipProvider` has no `delayDuration` prop → removed it.

### Verification

- Frontend: lint ✓, typecheck ✓, prettier ✓, `next build` ✓ (15 routes).
- Backend unchanged and green (20 tests).

### Remaining

- Frontend unit/component tests (Vitest + RTL) — TD-003.
- Flesh out AI workspace + trip data once the AI/data sprints land.

---

## 2026-06-30 — Sprint 2.2: LangGraph Multi-Agent Foundation

### Work completed

- Installed LangGraph 1.x + langchain-core.
- **Interface-first agents:** `BaseAgent` contract (plan/execute/validate/
  summarize) with shared `run()`; injected `LLMProvider` (Echo placeholder);
  registry/factory; `domain.py` normalized schemas; `ExecutionContext` event sink.
- Supervisor (routing-only, explainable) + 9 specialists (planner, destination,
  flight, hotel, restaurant, weather, budget, memory, concierge).
- LangGraph workflow: supervisor → parallel `Send` fan-out → synthesize, with a
  list-concat `results` reducer and isolated agent failures.
- `PlannerService` + `POST /api/v1/planner/run` and `GET /api/v1/planner/agents`
  (auth, rate-limited); returns result + real execution events.
- Frontend AI Planner workspace now calls the graph and renders the real
  timeline, per-agent status/summary, and budget breakdown.
- Diagrams: langgraph_graph, agent_sequence, agent_execution_flow,
  supervisor_decision_tree. Agents README documents the structure.

### Problems encountered & solutions

- mypy: `no-any-return` on config/state access and node input type-var →
  `cast()` + a dedicated `AgentTask` TypedDict for the worker node.

### Verification

- Backend: Ruff/Black/Mypy (70 files)/Pytest (**25**) green.
- Live: `/planner/run` routed 9 agents, emitted 21 real events, synthesized a
  final response. Frontend lint/typecheck/build green.

### Remaining

- Real LLM provider (Gemini) + agent prompts; streaming events (SSE/WS).
- Frontend tests (TD-003).

---

## 2026-06-30 — Sprint 2.3: Gemini Integration (completed)

### Work completed

- Layered LLM (`integrations/llm`): `LLMProvider` + `GeminiProvider`
  (google-genai) + `EchoProvider`; `LLMService` (retries/timeout/token accounting/
  structured fallback). **Live on gemini-2.5-pro** (completions + structured).
- Prompt Registry (`app/prompts/<agent>/vN.md`) + loader; agents wired through
  the service + registry with structured outputs.
- Tool-calling foundation (`app/agents/tools/`): base + registry + 5 tool stubs.
- SSE streaming (`/planner/stream`) — live-verified events arrive incrementally
  (+3s…+10s); frontend AI Planner consumes the stream (live timeline + status).
- Token monitoring in responses; 4 diagrams.

## 2026-06-30 — Sprint 2.4: Pinecone Memory & Personalization

### Work completed

- Embedding layer (`gemini-embedding-001`, 768d, hashing fallback) +
  EmbeddingService. **Live-verified** semantics.
- Vector store (`integrations/vectorstore`): `VectorStore` + Pinecone (auto-creates
  serverless index) + in-memory (singleton); factory by env.
- Memory: `memory_records` model + migration (`92be25de6e09`) + repository;
  `MemoryManager` (vector) + `MemoryService` (PG + vector) + retriever + summarizer;
  per-user namespace isolation.
- Planner retrieve-before / store-after + personalization via `memory_context`.
- Memory API (`/api/v1/memory` list/preferences/delete) + frontend Travel Memory page.
- Deployment: dedicated `app/core/cors.py` (env-driven, prod-safe).
- 4 diagrams (memory_architecture/pinecone_flow/memory_lifecycle/semantic_search).

### Problems encountered & solutions

- `text-embedding-004` unavailable for the key → switched to `gemini-embedding-001`
  (768d via `output_dimensionality`).
- GZip buffered SSE → `Content-Encoding: identity` on the stream response.
- In-memory store per-instance lost data across requests → made it a process singleton.

### Verification

- Backend: Ruff/Black/Mypy/Pytest green (memory isolation, type-filter, recall,
  forget, MemoryService PG+vector). Live Gemini embeddings + planner.

### Remaining

- Add `PINECONE_API_KEY` for live Pinecone; CI Postgres; frontend tests (TD-003).

## Sprint 2.5 — Real Travel Providers & Tool Integration (2026-06-30)

### What shipped

- Provider abstraction `Agent → Tool → Provider → External API` across six
  domains under `app/integrations/`: flights + hotels (Amadeus, shared OAuth
  client), places (Google Places New), weather (OpenWeather), currency
  (open.er-api.com — live, keyless), maps foundation (Google Geocoding + haversine).
- Each domain: interface + normalized models, a live provider, a deterministic
  `offline` fallback, and a `factory` that picks live (key present) vs offline.
- Shared infra: typed `ProviderError` hierarchy, resilient `HttpClient`
  (timeout/backoff/status→error), `ProviderCache` (Redis or in-process), shared
  `AmadeusClient`.
- Tools rewired to call providers with `call_with_fallback` (live→offline);
  exposed to agents as a `ToolBox` on `ExecutionContext`. Agents flight/hotel/
  restaurant/weather/destination/budget now use real data. Added `origin` +
  `currency` to `PlanningRequest`.
- Frontend: AI Planner Trip tab renders live flights/stays/dining/attractions/
  weather + converted budget with Live/Estimated badges; memory page moved to
  TanStack Query.
- 23 new backend tests (offline providers, tool fallback, cache, HTTP error
  mapping, live-payload parse) → 55 total. 4 Mermaid diagrams.

### Problems encountered & solutions

- New agents were placed in `agent.py` but the package convention registers via
  `__init__.py` → made each `__init__.py` re-export from `agent.py`.
- `Provider` ABC had no abstract methods (marker base) → ruff B024 per-file-ignore.
- mypy `no-any-return`/`attr-defined` in new code → explicit annotations + `cast`.
- Windows `asyncio + network + app import` lost buffered stdout on shutdown →
  verified live FX via a direct httpx 200 + a deterministic injected-payload test
  instead of relying on flaky interactive stdout.
- Frontend lint (`react-hooks/set-state-in-effect`) on the 2.4 memory page →
  migrated to TanStack Query.

### Verification

- Backend: Ruff ✓, Black ✓, Mypy (app) ✓ 150 files, Pytest ✓ 55 passed.
- Frontend: format ✓, lint ✓, typecheck ✓, build ✓ (17 routes).
- Live: open.er-api.com reachable (HTTP 200, expected payload shape); offline
  fallback + tool degradation covered by tests.

### Follow-up (same day) — booking deep-links + live Pinecone

- **Booking deep-links** (the product owner's metasearch decision): added
  `app/integrations/shared/booking.py` (pure URL builders — Google Flights,
  Booking.com, Google Maps), `booking_url` on flight/hotel results + `maps_url`
  on places, and population in the tool layer (works for live *and* offline,
  no network). `BOOKING_AFFILIATE_ID` config makes hotel links affiliate-tagged.
  Frontend: Book/Map buttons on every result card. See ADR-S2.5-05.
- **Currency verified live end-to-end** through the tool: 100 USD → 87.60 EUR
  (`is_live=true`, source `open.er-api.com`).
- **Pinecone activated**: key added to gitignored `.env`; verified live via the
  app factory (health ✓, upsert + semantic query score 1.0, namespace cleanup ✓).
  Memory now persists in live Pinecone instead of in-memory.
- +4 backend tests (booking builders + per-tool link population) → **63 total**.
- Re-verified all gates: Ruff ✓, Black ✓, Mypy ✓ 151 files, Pytest ✓ 63;
  frontend format/lint/typecheck/build ✓.

### Remaining

- Add Amadeus/Google/OpenWeather keys to go live (currency + Pinecone already live).
- Set `REDIS_URL` for shared caching; backend image proxy for Places photos.
