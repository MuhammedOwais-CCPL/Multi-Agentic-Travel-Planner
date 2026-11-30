# PROJECT_STATE

> Snapshot of where the project is right now. Updated every checkpoint.

**Last updated:** 2026-06-30

## Current phase / sprint

- **Phase 00** (Engineering Discovery & Architecture) — architecture docs and
  diagrams authored by the product owner; formal Phase-00 deliverables to be
  produced when scheduled.
- **Sprint 1.1 — Repository Initialization** — ✅ complete.
- **Sprint 1.2 — Backend Foundation** — ✅ complete.
- **Sprint 1.3 — Database Foundation** — ✅ complete.
- **Sprint 1.4 — Authentication & Identity** — ✅ implementation complete,
  **awaiting approval**. (Argon2 + JWT access/refresh, auth API, rate limiting,
  premium frontend auth, 20 backend tests, diagrams.)
- **Sprint 2.1 — Premium Application Shell** — ✅ complete.
- **Sprint 2.2 — LangGraph Multi-Agent Foundation** — ✅ complete.
- **Sprint 2.3 — Gemini Integration** — ✅ complete (layered LLM service +
  provider, structured outputs, prompt registry, tools foundation, SSE streaming,
  token monitoring, 4 diagrams). Live on gemini-2.5-pro.
- **Sprint 2.4 — Pinecone Memory & Personalization** — ✅ complete.
  (Embedding layer, vector store [Pinecone + in-memory], MemoryService
  [PG + vectors], retrieve-before/store-after, Travel Memory UI, 4 diagrams.)
- **Sprint 2.5 — Real Travel Providers & Tool Integration** — ✅ implementation
  complete, **awaiting approval**. Provider abstraction (Agent → Tool → Provider
  → External API) for flights/hotels (Amadeus), places (Google Places), weather
  (OpenWeather), currency (open.er-api.com, live keyless), maps foundation
  (Google Geocoding). Every provider has an offline fallback + a factory; tools
  degrade live→offline on error. Shared HTTP client (timeout/retry/typed errors),
  Redis/in-memory response cache, shared Amadeus OAuth client. Agents now fetch
  real data via `context.tools`. **Booking deep-links** (metasearch redirect):
  results carry a real Google Flights / Booking.com / Google Maps link, pre-filled
  with the trip details (the external site handles payment); affiliate-ready via
  `BOOKING_AFFILIATE_ID`. Frontend renders flights/stays/dining/attractions/
  weather/FX with Live/Estimated badges + Book/Map buttons. 63 backend tests.
  4 diagrams. Currency verified live; other providers build-first (activate by
  adding keys to `.env`).
- **Landing page** — premium marketing homepage built ahead of schedule at the
  product owner's explicit request (a deliberate deviation from Sprint 1.1's
  "foundation only" constraint).

## Completed

- Monorepo structure and tooling.
- Backend foundation (FastAPI, Poetry, SQLAlchemy/Alembic, Ruff/Black/Mypy/Pytest).
- Frontend foundation (Next.js 16, Tailwind v4, shadcn/ui, Framer Motion, Zustand, ESLint/Prettier).
- Per-service Dockerfiles + root `docker-compose.yml` (postgres, redis, backend, frontend).
- Environment templates (root + per service).
- Living documentation initialized (this file + AI_CONTEXT, ADRs, journal, tech debt).
- GitHub Actions CI workflow.

- **Sprint 2.6 — Gap Resolution** — ✅ Critical + High gaps from
  `docs/engineering-playbook/GAP_ANALYSIS.md` resolved: **trip persistence**
  (`/api/v1/trips` CRUD + `Trip`/`Budget` rows + `trips.notes` migration +
  frontend My Trips + "Save trip"); **honest landing claims** (fabricated
  differentiators replaced with real ones); **explainable reconciliation + real
  Trip Health Score** (synthesize step, shown in the planner); **user
  preferences API** (`/api/v1/profile/preferences` + Settings page); **frontend
  tests** (Vitest + RTL); deviation **ADRs** (S2.6-01..06). Backend 76 tests;
  frontend 6 tests. Medium/Low items catalogued for the polish pass.

## Current checkpoint

Sprint 2.6 (gap resolution) complete — Critical/High closed. Medium/Low polish next.

## Pending work (next)

- Optional keys to enrich live data: `AMADEUS_API_KEY`/`AMADEUS_API_SECRET`
  (flights+hotels, free test tier, no card), `OPENWEATHER_API_KEY` (free, no
  card). `GOOGLE_MAPS_API_KEY` is optional only — places already run **live and
  card-free via OpenStreetMap**. (Currency + Pinecone + OSM places verified live.)
- Set `REDIS_URL` to move provider caching from in-process to Redis.
- Backend image proxy for Google Places photos (avoids exposing the key) — TD.
- Turn-by-turn routing (Directions API) behind the existing maps interface.
- Conversation summarization wired into long threads (summarizer exists).
- Set up frontend unit/component tests (Vitest + RTL) — TD-003.
- Run migrations/integration tests against Postgres in CI (currently SQLite).
- Move tokens from localStorage to httpOnly cookies (TECH_DEBT).
- Wire `/ready` Redis ping once the cache layer is used (DB ping is done).
- Run migrations/integration tests against Postgres in CI (currently SQLite).

## Known issues

- Vector DB technology conflict between docs and diagram (non-blocking).
- See `TECH_DEBT.md` for the full list.

## Upcoming milestones

Authentication, database models, LangGraph orchestration, AI agents, and the
product UI — all in later sprints.
