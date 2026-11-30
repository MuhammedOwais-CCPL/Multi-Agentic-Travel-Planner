# ARCHITECTURE_DECISIONS

> Record of significant engineering decisions. Each entry: Decision, Reason,
> Alternatives Considered, Trade-offs, Consequences. Phase-00 will add the
> formal ADR-001…ADR-010 set; the entries below capture decisions actually made
> during Sprint 1.1.

---

## ADR-S1.1-01 — Monorepo layout

- **Decision:** Single repository with `frontend/` and `backend/` plus shared
  `docs/`, `docker/`, `scripts/`, `infrastructure/`, `assets/`, `.github/`.
- **Reason:** One source of truth, atomic cross-stack changes, simpler local
  setup and CI for a small team / learning project.
- **Alternatives:** Separate repos per service.
- **Trade-offs:** Larger repo; must keep service boundaries disciplined.
- **Consequences:** CI runs per-service jobs; tooling is scoped per folder.

## ADR-S1.1-02 — Backend dependency manager: Poetry

- **Decision:** Use Poetry (in-project virtualenv).
- **Reason:** Sprint brief prefers Poetry; deterministic locking, clean
  dependency groups (dev vs runtime).
- **Alternatives:** uv (faster, newer); pip + requirements.txt.
- **Trade-offs:** Slightly slower installs than uv; extra tool to install.
- **Consequences:** `poetry.lock` committed; Docker build installs via Poetry.

## ADR-S1.1-03 — Frontend package manager: npm

- **Decision:** Use npm.
- **Reason:** Ships with Node, zero extra setup, fully supported by
  create-next-app; pnpm not installed in the environment.
- **Alternatives:** pnpm (faster, disk-efficient), yarn.
- **Trade-offs:** Slower/larger installs than pnpm.
- **Consequences:** `package-lock.json` committed; CI uses `npm ci`.

## ADR-S1.1-04 — Frontend stack versions

- **Decision:** Next.js 16 (App Router, `src/`), React 19, Tailwind v4,
  shadcn/ui (`base-nova` preset, Base UI primitives), Framer Motion, Zustand.
- **Reason:** Matches the prescribed stack with current stable releases.
- **Alternatives:** Pinning older majors (Next 14, Tailwind v3, Radix-based shadcn).
- **Trade-offs:** Next 16 / Tailwind v4 are newer with some breaking changes vs
  older tutorials; mitigated by consulting bundled Next docs.
- **Consequences:** Some patterns differ from pre-v4 references; documented as
  encountered.

## ADR-S1.1-05 — Backend layered structure + app factory

- **Decision:** `app/` split into `core`, `api`, `db`, `models`, `schemas`,
  `services`, `repositories`; FastAPI built via a `create_app()` factory.
- **Reason:** Enforces clean architecture and dependency direction; the factory
  makes the app testable without import side effects.
- **Alternatives:** Single-module app; global app instance only.
- **Trade-offs:** More upfront structure for a currently small app.
- **Consequences:** Feature layers have a clear home; empty packages document intent.

## ADR-S1.1-06 — Docker: standalone/multi-stage images + dev compose

- **Decision:** Multi-stage Dockerfiles (Next.js `standalone`, Poetry builder
  for backend), non-root runtime users, root `docker-compose.yml` running
  postgres + redis + backend + frontend.
- **Reason:** Small, production-shaped images; one command to run the stack.
- **Alternatives:** Single-stage images; running services without containers.
- **Trade-offs:** More complex Dockerfiles.
- **Consequences:** Backend dev container mounts only `app/` for hot reload to
  preserve the image virtualenv.

## ADR-S1.1-07 — Infrastructure health endpoint within a feature-free sprint

- **Decision:** Include a single `GET /health` liveness endpoint.
- **Reason:** Required to prove the app runs and to support container/orchestrator
  health checks; treated as infrastructure, not a business endpoint.
- **Alternatives:** Ship zero routes.
- **Trade-offs:** Mild tension with the "no REST endpoints" constraint.
- **Consequences:** Documented as an infra exception; removable on request.

## ADR-S1.1-08 — Vector database: OPEN (Pinecone vs Qdrant)

- **Decision:** **Deferred.** Not implemented this sprint.
- **Reason:** Written docs (Charter, Phase-00, Master Guide) specify Pinecone;
  the architecture diagram specifies Qdrant. The conflict must be resolved
  deliberately, not silently.
- **Alternatives:** Pinecone (managed SaaS) vs Qdrant (self-hostable, OSS).
- **Trade-offs:** Cost/managed-ops (Pinecone) vs control/self-host (Qdrant).
- **Consequences:** Tracked in `TECH_DEBT.md`; to be settled in ADR-007 during
  Phase-00 / before vector work begins. `.env.example` currently lists a
  Pinecone placeholder (commented) per the written docs.

---

## ADR-S1.2-01 — Standardized response envelope

- **Decision:** All endpoints return `{ success, message, data, meta }`
  (`APIResponse[T]`); errors mirror it via `ErrorResponse`.
- **Reason:** One predictable client contract; metadata (request_id) travels with
  every response; typed `data` keeps per-endpoint safety.
- **Alternatives:** Returning bare payloads.
- **Trade-offs:** Slight verbosity; one level of nesting.
- **Consequences:** Future endpoints follow this shape unless justified.

## ADR-S1.2-02 — Centralized exception handling

- **Decision:** An `AppException` hierarchy plus handlers for AppException,
  validation, HTTP, and unexpected errors; stack traces logged, never exposed.
- **Reason:** Business code raises domain errors without web-framework coupling;
  consistent, safe error responses.
- **Consequences:** New domain errors subclass `AppException` and need no handler
  changes.

## ADR-S1.2-03 — Middleware stack & ordering

- **Decision:** RequestContext (outer) → GZip → TrustedHost → CORS →
  SecurityHeaders (inner), installed by `register_middleware`.
- **Reason:** RequestContext outermost times the full pipeline and guarantees a
  request ID on every response/log; ordering is explicit and documented.
- **Consequences:** Added behaviours slot into a known, intentional order.

## ADR-S1.2-04 — Request-correlated structured logging

- **Decision:** JSON logs to stdout with a `request_id` contextvar injected via a
  logging filter; uvicorn loggers routed through the same handler.
- **Reason:** Correlate all logs for a request; single stream for ops; ready for
  future LangGraph agent logs to integrate.
- **Consequences:** Agent execution will reuse the same logging context.

## ADR-S1.2-05 — Root diagnostics + `/api/v1` versioning

- **Decision:** `/health`, `/ready`, `/version` at root (orchestrator
  convention); all feature endpoints under `/api/v1`.
- **Reason:** Probes shouldn't be versioned; versioning from day one allows a
  future `/api/v2` without disruption.
- **Consequences:** `/ready` will gain real dependency checks when DB/Redis land.

## ADR-S1.2-06 — Generic base repository / service

- **Decision:** Provide `BaseRepository[ModelType]` (async CRUD) and a thin
  `BaseService` base.
- **Reason:** Reduce duplication; enforce the repository/service layering ahead of
  feature work.
- **Trade-offs:** Slightly abstract with no models yet.
- **Consequences:** Concrete repositories/services extend these in later sprints.

## ADR-S1.2-07 — Landing page deviation (owner-requested)

- **Decision:** Built a full premium marketing landing page during the foundation
  phase, beyond Sprint 1.1's "no UI" constraint.
- **Reason:** Explicit product-owner instruction overrides the sprint constraint.
- **Consequences:** Logged here and in PROJECT_STATE/DEVELOPMENT_JOURNAL so the
  record stays accurate; production UI work formally resumes per the sprint plan.

---

## ADR-S1.3-01 — UUID primary keys (not integers)

- **Decision:** All tables use UUID PKs via `UUIDMixin` (generic `Uuid` type).
- **Reason:** Non-enumerable (security), client/app-side generation without a DB
  round-trip, collision-free merges across services — fits a distributed,
  multi-agent system.
- **Trade-offs:** 16 bytes vs 4–8; slightly larger indexes. Acceptable.
- **Consequences:** Generic `Uuid` maps to native `UUID` on PG, portable form on
  SQLite (tests).

## ADR-S1.3-02 — Shared mixins for common columns

- **Decision:** `TimestampMixin`, `UUIDMixin`, `SoftDeleteMixin`, `AuditMixin`.
- **Reason:** DRY, consistent columns across tables; soft-delete and audit
  fields are in place now so adding their logic later needs no migrations of
  every table.
- **Consequences:** Soft-delete/audit columns exist but are inert until later
  sprints implement the behaviour.

## ADR-S1.3-03 — Alembic naming convention + model-driven autogenerate

- **Decision:** Deterministic `naming_convention` on `Base.metadata`; Alembic
  `env.py` imports `app.models` so autogenerate sees every table.
- **Reason:** Stable constraint/index names produce clean, reviewable, reversible
  migration diffs across environments.
- **Consequences:** Initial migration `7d66e5d3c9cb` generated and applied.

## ADR-S1.3-04 — Entity relationships & cardinality

- **Decision:** User 1:1 UserPreference, User 1:N Trip, User 1:N Conversation,
  Trip 1:1 Budget, Trip 1:N Conversation (optional). One-to-ones enforced by
  unique FKs. `ON DELETE CASCADE` for owned children; `SET NULL` for the
  optional Trip→Conversation link.
- **Reason:** Matches the product model; DB-level integrity over app-only rules.
- **Consequences:** Money stored as `Numeric(12,2)`; `planning_status` is an enum.
  ERD documented in `docs/diagrams/database_erd.md`.

## ADR-S1.3-05 — SQLite (in-memory) as the test database

- **Decision:** Tests use `sqlite+aiosqlite:///:memory:`; runtime uses Postgres.
- **Reason:** Fast, isolated, no external service in unit tests; portable ORM
  types keep models valid on both.
- **Trade-offs:** SQLite won't catch PG-specific behaviour (enums, JSONB, native
  UUID). Mitigation: run migrations/integration tests against Postgres in CI
  (tracked in TECH_DEBT).

---

## ADR-S1.4-01 — Argon2id for password hashing

- **Decision:** Hash passwords with Argon2id (`argon2-cffi`).
- **Reason:** OWASP-recommended, memory-hard (resists GPU/ASIC cracking); PHC winner.
- **Alternatives:** bcrypt (fine, less memory-hard), PBKDF2 (weaker).
- **Consequences:** `needs_rehash` allows transparent cost upgrades later.

## ADR-S1.4-02 — JWT access + refresh (rotation)

- **Decision:** Short access (15m) + long refresh (7d), HS256, claims
  sub/type/iat/exp/jti; rotate on refresh; enforce token `type`.
- **Reason:** Standard stateless auth; short access limits leak damage; refresh
  avoids constant re-login; `jti` enables future revocation.
- **Alternatives:** Server-side sessions; single long-lived token.
- **Trade-offs:** Stateless = no instant revocation yet (mitigated by `jti` +
  future blacklist).

## ADR-S1.4-03 — Rate limiting on auth endpoints

- **Decision:** slowapi limits on `/login` (5/min) and `/register` (10/min),
  standardized 429 envelope.
- **Reason:** Mitigate brute-force / credential stuffing.
- **Consequences:** In-memory store now; Redis-backed for multi-instance later.

## ADR-S1.4-04 — Token storage: localStorage (interim)

- **Decision:** Frontend stores tokens in `localStorage` with a Zustand persist store.
- **Reason:** Simple, works with the bearer-token API client + auto-refresh.
- **Trade-offs:** XSS exposure vs httpOnly cookies. Tracked as TD-006; backend
  is cookie-ready for the future migration.

---

## ADR-S2.1-01 — Route groups for shell vs. dark-brand screens

- **Decision:** `(app)` group wraps authenticated routes in the themed shell;
  `(auth)` group is guest-only; the landing stays standalone. Marketing + auth
  are explicitly dark; the app uses semantic tokens and a theme toggle.
- **Reason:** Clean separation of chrome and theming; URLs stay flat.
- **Consequences:** New app pages just drop into `(app)` and inherit shell + guard.

## ADR-S2.1-02 — next-themes (class) + shadcn semantic tokens

- **Decision:** Light/dark via `next-themes` (default dark) using shadcn token
  variables; app components avoid hardcoded colors.
- **Reason:** A real theme toggle (sprint requirement) without per-component forks.
- **Trade-offs:** Marketing/auth kept dark-only to preserve their bespoke design.

## ADR-S2.1-03 — Zustand (client/UI) + TanStack Query (server state)

- **Decision:** Zustand for UI/auth/foundation stores; TanStack Query for server
  data fetching/caching.
- **Reason:** Right tool per concern — Zustand is minimal for ephemeral UI state;
  Query handles caching, refetch, and async lifecycle for API data (and future
  streaming-adjacent flows).
- **Consequences:** Conversation/trip/budget stores are typed but empty (no mock
  data) until the AI/data sprints.

## ADR-S2.1-04 — Reusable design-system layer

- **Decision:** shadcn primitives + custom `EmptyState`/`PageHeader`/`StatCard`
  and a `PlaceholderPage` scaffold; trip widgets as prop-driven components.
- **Reason:** Consistency and low future maintenance; secondary screens stay
  intentional (premium empty states) rather than blank.

## ADR-S2.1-05 — Builds must not depend on dev-only route types

- **Decision:** Exclude `.next/dev` from TS type-checking; rely on `.next/types`
  (build) for typed routes.
- **Reason:** Next regenerates `.next/dev/types` from `next dev`; stale dev types
  broke `next build`/`tsc`. Excluding them makes build/typecheck deterministic.

---

## ADR-S2.2-01 — Interface-first agents (BaseAgent contract)

- **Decision:** Every agent implements a common `BaseAgent` ABC
  (`plan/execute/validate/summarize`); `run()` centralizes timing, events, and
  error handling. The LLM is an injected `LLMProvider`, never called directly.
- **Reason:** Swap models, unit-test agents, add agents, and enforce consistent
  behavior/explainability — the thing most tutorials miss (owner-requested).
- **Consequences:** New agents implement 3–4 methods; orchestration is free.

## ADR-S2.2-02 — Consolidated agent package layout

- **Decision:** Each agent lives in its package `__init__.py` (class + inline
  prompt); normalized outputs centralized in `domain.py`.
- **Reason:** No real prompts/tools yet — per-agent `prompt.py`/`tools.py` would
  be near-empty. Keeps the package lean; splits cleanly when LLM/tools land.
- **Trade-offs:** Mild deviation from the sprint's suggested per-file structure
  (documented in `agents/README.md`).

## ADR-S2.2-03 — LangGraph supervisor + parallel Send + reducer merge

- **Decision:** `StateGraph` with a supervisor node, `Send` fan-out to selected
  agents in parallel, a list-concat reducer on `results`, and a synthesis node.
- **Reason:** Orchestrator-worker is the right pattern for a specialist team;
  parallelism for speed; reducer for clean concurrent writes.
- **Consequences:** A failing agent is isolated (failed `AgentResult`); graph is
  compiled once and reused, with per-run context passed via `config`.

## ADR-S2.2-04 — Deterministic supervisor routing (LLM intent later)

- **Decision:** Keyword/heuristic routing now; explainable `RoutingDecision`.
- **Reason:** No LLM this sprint; routing must still be real and testable.
- **Consequences:** Swapping in model-based intent changes only `route()`.

## ADR-S2.2-05 — Provider abstraction (no model wired)

- **Decision:** `LLMProvider` Protocol with `EchoLLMProvider` placeholder;
  `default_provider()` selects it.
- **Reason:** Build/run/test the whole graph before committing to a model; the
  real provider (Gemini) implements the same Protocol with zero agent changes.

---

## ADR-S2.3-01 — LLMService layer above providers

- **Decision:** Insert an `LLMService` between agents and providers
  (Agent → LLMService → Provider → Gemini). Owner-mandated layering.
- **Reason:** Centralize retries/timeouts/token accounting/fallback; swap models
  by swapping providers (OpenAI/Claude/DeepSeek/Llama/Mistral) without touching agents.

## ADR-S2.3-02 — Centralized versioned Prompt Registry

- **Decision:** Prompts in `app/prompts/<agent>/vN.md` with metadata + a loader;
  no inline prompt strings.
- **Reason:** Traceable, versioned, maintainable prompt changes per agent.

## ADR-S2.3-03 — SSE for streaming (not WebSockets)

- **Decision:** Stream execution events via SSE (`/planner/stream`); frontend
  reads via fetch stream. `Content-Encoding: identity` to avoid gzip buffering.
- **Reason:** One-way server→client, simpler over HTTP/proxies, no bidirectional
  channel needed. Verified events arrive in real time.

## ADR-S2.4-01 — PostgreSQL (metadata) + vector store (vectors)

- **Decision:** `memory_records` in Postgres is authoritative metadata; the
  vector store holds embeddings under a shared `vector_id`.
- **Reason:** Relational list/delete on Postgres; semantic search on the vector
  DB — each tool for its strength.

## ADR-S2.4-02 — Vector store behind an interface; Pinecone + in-memory

- **Decision:** `VectorStore` interface with `PineconeVectorStore` and
  `InMemoryVectorStore` (process singleton), chosen by factory from env.
- **Reason:** Runs offline now (in-memory), upgrades to Pinecone with a key; a
  Qdrant provider could drop in. Vector DB decision resolved → Pinecone.

## ADR-S2.4-03 — Per-user namespace isolation + Gemini embeddings

- **Decision:** Namespace `user::{user_id}`; metadata filters by type/conversation.
  Embeddings via `gemini-embedding-001` (768d, reuses Gemini key) + hashing fallback.
- **Reason:** Strict per-user isolation; reuse the existing key; deterministic
  offline embeddings for tests.

## ADR-S2.4-04 — Memory integration at the orchestration boundary

- **Decision:** `PlannerService` retrieves memory **before** the graph and stores
  **after**; agents personalize via `PlanningRequest.memory_context`.
- **Reason:** Keeps graph nodes free of DB sessions; agents stay pure; memory
  never breaks a run (failures are logged and swallowed).

## ADR-S2.4-05 — Dedicated CORS config (deployment readiness)

- **Decision:** `app/core/cors.py` builds env-driven CORS config; never wildcard
  origins with credentials.
- **Reason:** Production-safe, explicit CORS as deployment approaches.

## ADR-S2.5-01 — Four-layer provider abstraction (Agent → Tool → Provider → API)

- **Decision:** No agent calls an external API directly. Each domain exposes a
  `*Provider` interface (`app/integrations/<domain>/base.py`) with a live impl, an
  offline impl, and a `factory`. Tools (`app/agents/tools`) sit above providers
  and are handed to agents as a `ToolBox` on the execution context.
- **Reason:** Vendors are replaceable without touching agent/graph/UI code;
  agents are unit-testable with fake providers; one consistent normalization point.

## ADR-S2.5-02 — Offline fallback per provider + Live/Estimated provenance

- **Decision:** Every domain ships a deterministic offline provider. Tools wrap
  primary + offline and degrade on any `ProviderError` via `call_with_fallback`.
  Normalized results carry `source` + `is_live`; the UI badges Live vs Estimated.
- **Reason:** The app must be fully functional with zero keys and never fabricate
  data silently — degraded data is explicitly labelled, satisfying the golden rules.

## ADR-S2.5-03 — Provider selection: Amadeus, Google Places, OpenWeather, open.er-api.com

- **Decision:** Flights + hotels → Amadeus Self-Service (free test tier, shared
  OAuth client); places/attractions → Google Places API (New); weather →
  OpenWeather; currency → open.er-api.com (keyless, live now); maps foundation →
  Google Geocoding + haversine.
- **Reason:** Each is the most developer-friendly option with a free/sandbox tier
  for its domain. All are keyed via env; currency needs no signup so it is live.
- **Limitations:** Amadeus test data is sandbox-scale; Google Places photos are
  not surfaced (would leak the key client-side — needs a backend image proxy);
  routing is straight-line only this sprint. Documented in TECH_DEBT.

## ADR-S2.5-04 — Response caching (Redis when available, else in-process)

- **Decision:** A `ProviderCache` (Redis via `redis.asyncio` when `REDIS_URL` set,
  else a per-process TTL dict) fronts live providers; keys hash the call params;
  cache errors degrade to a miss and never break a request.
- **Reason:** Cut latency + protect free-tier quotas; works with or without Redis.

## ADR-S2.5-05 — Booking via metasearch redirect (deep links), not a booking engine

- **Decision:** The product is a travel *planner*. Results carry a pure-function
  deep link (`app/integrations/shared/booking.py`) to a real booking site —
  Google Flights (flights, route-level), Booking.com (hotels, per-result), Google
  Maps (places) — pre-filled with the trip details. The external site handles
  payment, ticketing, and liability. Links are populated in the tool layer, so
  they work identically for live and offline results and never trigger a network
  call. A `BOOKING_AFFILIATE_ID` toggles Booking.com affiliate tagging (config
  only — no code change).
- **Reason:** Real in-app booking requires production provider access, an airline
  consolidator/IATA agreement, and a payment processor — out of scope and a legal
  burden. The redirect model is how Google Flights / Kayak / Skyscanner operate:
  it delivers real, actionable options without fabricating a booking, satisfying
  the no-fabricated-data rule. Affiliate links add an optional revenue path later
  with zero rework.
- **Alternatives considered:** (a) Amadeus Flight Create Orders / hotel booking —
  rejected: test env doesn't issue real tickets, production needs commercial
  agreements; (b) no outbound links (display only) — rejected: less useful, user
  explicitly wanted a path to book.

# Sprint 2.6 — Gap Resolution (Critical/High from GAP_ANALYSIS.md)

## ADR-S2.6-01 — Trip persistence (TripRepository + TripService + /api/v1/trips)

- **Decision:** Planner output is now persisted on demand: `POST /api/v1/trips`
  creates a user-owned `Trip` (+ optional `Budget`) from a completed plan; the
  frontend "Save trip" button posts it and the Trips page lists it. Added a
  `trips.notes` column (migration `b1c2d3e4f5a6`) for the plan summary.
- **Reason:** Closes Critical gap C1 — the charter promises saved trips; models
  existed but were never written. Trips are now durable and per-user.

## ADR-S2.6-02 — Honest capability claims (no fabricated differentiators)

- **Decision:** Replaced the unbuilt landing claims (What-if simulator, Real-time
  replanning, Plan together) with real capabilities (live data, Trip Health
  Score, weather-aware planning, one-tap booking). Trip Health Score is now a
  real backend feature.
- **Reason:** Closes Critical gap C2; restores golden-rule #1 (never fabricate).

## ADR-S2.6-03 — Explainable reconciliation via the synthesize step + Trip Health Score

- **Decision:** Rather than a separate Conflict-Resolver agent, the synthesize
  node computes a deterministic, explainable `trip_health` over the specialists'
  real outputs — scoring budget fit, interest coverage, data liveness, variety,
  and weather readiness, with plain-language `notes` explaining the trade-offs.
- **Reason:** Delivers the charter's "agents debate → planner resolves, and you
  see how" promise as evidence-based reconciliation, without fabricating a debate
  transcript. (Phase-00's standalone Conflict-Resolver / Recommendation agents
  are consolidated here — see ADR-S2.6-04.)

## ADR-S2.6-04 — Agent roster consolidation (vs. Phase-00 design)

- **Decision:** The implemented roster intentionally consolidates Phase-00's
  proposed agents: **Activity** → folded into the destination agent (attractions
  via the places tool); **Booking Coordinator** → metasearch deep-links
  (ADR-S2.5-05), not an agent; **Conflict Resolver / Recommendation** → the
  synthesize/reconciliation step (ADR-S2.6-03); **RAG Manager** → `MemoryService`
  (retrieve-before/store-after) rather than a distinct agent.
- **Reason:** Fewer moving parts, same capabilities, all behind the `BaseAgent` /
  service contracts. Recorded per golden-rule #7 (explain deviations).

## ADR-S2.6-05 — Centralized prompt/tool/schema layout (vs. Sprint 2.2 per-agent files)

- **Decision:** Prompts live in `app/prompts/<agent>/vN.md` (versioned registry),
  tool definitions in `app/agents/tools/`, and normalized schemas in
  `app/agents/domain.py` — instead of per-agent `prompt.py`/`tools.py`/`schemas.py`
  files.
- **Reason:** Matches the prompt-registry decision (single source of truth,
  versionable), avoids duplication, and keeps agents thin. Functionally
  equivalent to the spec's intent.

## ADR-S2.6-06 — User preferences API (profile)

- **Decision:** Added `GET/PUT /api/v1/profile/preferences` backed by the
  existing `UserPreference` model (partial updates), wired to the Settings page.
- **Reason:** Closes High gap H2 — the model existed but had no API; preferences
  now persist and feed personalization alongside memory.

## ADR-S3.0-01 — Architectural audit outcome (Sprint 3, Block A)

- **Decision:** A three-dimension audit (backend layering, frontend, agents +
  integrations) confirmed the architecture is sound: **no layer violations, no
  circular imports, a consistent `APIResponse[T]` envelope, and correct auth
  dependencies**. Agents conform to `BaseAgent` and reach the model only through
  `LLMService`; providers sit behind tools with offline fallbacks. No redesign
  was warranted, so only behavior-preserving fixes were applied.
- **Applied (no behavior change):**
  - Planner tool failures (POI + weather lookups) now **log a warning** instead
    of failing silently — the itinerary still degrades gracefully, but the
    failure is now observable (was a silent empty result).
  - Removed confirmed **dead code**: three never-imported Zustand stores
    (`use-budget-store`, `use-conversation-store`, `use-trip-store`) and the
    unused `placeholder-page` component.
  - De-duplicated the short-date formatter into `lib/format.ts` (`fmtShortDate`),
    used by the Trips and Itineraries pages.
- **Deferred (documented in TECH_DEBT, not changed here to preserve behavior /
  avoid a migration):** the unwired `Conversation` model (removal needs a
  migration), the `VerifiedUser`/`AdminUser` RBAC scaffolding, provider
  cache-key boilerplate duplication, and optional per-agent `validate()`
  overrides.
- **Reason:** Sprint 3 is hardening, not redesign — verify first, fix only what
  is safe, record the rest.

## ADR-S3.0-02 — Security & error-handling audit (Sprint 3, Block C)

- **Decision:** A security + resilience audit confirmed strong fundamentals —
  Argon2id password hashing, sound JWT claims (`sub`/`type`/`iat`/`exp`/`jti`)
  with signature+expiry verification, per-user authorization on every object
  endpoint (no IDOR), SQLAlchemy ORM throughout (no raw SQL / injection), a
  global exception handler + `AppException` hierarchy, provider `call_with_fallback`
  offline degradation, best-effort Redis, CORS that disables credentials on
  wildcard, and prod security headers. Only safe, high-value fixes were applied.
- **Fixed (behavior-preserving):**
  - **No internal error leakage** — the SSE planner stream and per-agent failure
    results no longer return `str(exc)` to the client; they log full detail
    server-side and return a generic message (Phase-7 goal met).
  - **Rate-limited `/auth/refresh`** (10/min) — it was the one auth endpoint left
    unthrottled, so a stolen refresh token can't be exercised in a loop.
  - **Production JWT-secret guard** — `Settings` now fails fast if
    `ENVIRONMENT=production` with a weak/short/"dev"/"change-me" `JWT_SECRET`
    (never fires in dev/test).
  - **Silent image-enrichment swallow now logs** (observability).
- **Operational (owner action, not code):** the Gemini/Pinecone/Amadeus/
  positionstack keys were shared in chat — **rotate them**. `.env` is gitignored
  and was never committed (git history verified clean), so there is no repo leak.
- **Accepted risks (documented in TECH_DEBT):** JWT in `localStorage` (TD-006;
  migrate to httpOnly cookies), stateless refresh (TD-007; jti-blacklist ready),
  and prompt-injection exposure is low — agents are read-only, memory is
  user-scoped, and model output is informational (never trusted for control flow).
- **Reason:** Meets Phase 5 + 7 acceptance without redesign; the two remaining
  auth-storage items are tracked, not silently ignored.
