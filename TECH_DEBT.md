# TECH_DEBT

> Known shortcuts, deferrals, and follow-ups. Tracked openly so they are not
> forgotten. Each item: what, why, impact, proposed resolution.

---

## TD-001 — Vector DB choice ✅ RESOLVED (Pinecone)

- **Resolution:** Pinecone chosen and implemented
  (`integrations/vectorstore/pinecone_store.py`) with an in-memory fallback;
  live-verified. `.env.example` + AI_CONTEXT updated. Closed in Sprint 2.4.

## TD-002 — No pre-commit hooks yet

- **What:** Lint/format/type checks run in CI but not locally pre-commit.
- **Why:** Out of scope for the foundation sprint.
- **Impact:** Contributors may push commits that fail CI.
- **Resolution:** Add `pre-commit` (Ruff/Black + Prettier/ESLint) in a later sprint.

## TD-003 — Frontend automated tests ✅ RESOLVED

- **Resolution:** Vitest + React Testing Library added (`npm test`) with unit +
  component tests; `test`/`test:watch` scripts wired. Closed in Sprint 2.6.

## TD-007 — Refresh-token revocation is stateless (no jti blacklist)

- **What:** Refresh rotation issues a new pair but does not invalidate the prior
  refresh token; logout is stateless.
- **Why:** Acceptable foundation per Sprint 1.4 ("blacklist-ready"); the design
  is ready for a store-backed blacklist.
- **Impact:** A leaked refresh token stays valid until expiry.
- **Resolution:** Add a Redis-backed jti revocation list checked on refresh +
  populated on logout/rotation.

## TD-006 — Tokens stored in localStorage

- **What:** The frontend stores JWT access/refresh tokens in `localStorage`.
- **Why:** Pragmatic for the auth sprint; simple to implement.
- **Impact:** Susceptible to XSS token theft (vs httpOnly cookies).
- **Resolution:** Move to httpOnly, Secure, SameSite cookies; the backend is
  already designed to support cookie-based auth. Pair with CSRF protection.

## TD-005 — Tests use SQLite, not Postgres

- **What:** Unit/relationship tests run on in-memory SQLite (aiosqlite); only the
  initial migration was exercised against real Postgres (manually).
- **Why:** Fast, no external service required in unit tests.
- **Impact:** SQLite won't catch PG-specific behaviour (native enum/JSONB/UUID,
  certain constraints).
- **Resolution:** Add a Postgres service to CI and run `alembic upgrade head` +
  integration tests against it.

## TD-004 — `/health` endpoint is unversioned and minimal

- **What:** Liveness only; no readiness check (DB/Redis connectivity).
- **Why:** No dependencies are wired at startup yet.
- **Impact:** Cannot yet detect dependency outages via health.
- **Resolution:** Add a `/ready` check once DB/Redis are integrated.

## TD-007 — Google Places photos not surfaced

- **What:** Place results omit photo URLs.
- **Why:** The Places photo endpoint requires the API key in the URL; returning
  that to the browser would leak a billable secret (golden rule: never expose
  secrets).
- **Impact:** No imagery for restaurants/attractions in the UI.
- **Resolution:** Add a backend image proxy that fetches the photo server-side
  with the key and streams it to the client; then populate `photo_url`.

## TD-008 — Maps routing is straight-line only

- **What:** `MapsProvider.route` returns a haversine (great-circle) distance.
- **Why:** Sprint 2.5 scoped maps as a foundation.
- **Impact:** No real driving/transit distance or time.
- **Resolution:** Add a Directions API call behind the existing `MapsProvider`
  interface (live), with the haversine estimate as the offline fallback.

## TD-009 — Provider live calls unverified in CI/sandbox

- **What:** Only the keyless currency endpoint was reachable to verify live;
  Amadeus/Google/OpenWeather are build-first (no keys yet).
- **Why:** Keys are user-provided; the sandbox has limited interactive stdout.
- **Impact:** Live parsing for keyed providers is covered by unit tests against
  captured payload shapes, not yet against the real APIs.
- **Resolution:** Add keys to `.env` and run a live smoke test per provider;
  optionally add contract tests recorded via VCR-style fixtures.

## TD-010 — Saved trips don't persist most agent outputs ✅ RESOLVED

- **Resolution:** The `Trip` model + `TripCreate`/`TripView` now carry a
  `recommendations` blob (flights, flight_pick, hotels, hotel_pick, restaurants,
  attractions, transport, weather); the planner persists it server-side on save
  (`trip_from_plan.build_trip_create_from_plan`), and the Itineraries/Budget
  pages render it via `TripRecommendationsView`. Migration `f5a6b7c8d9e0`.
  Superseded the description below.

<details><summary>Original entry</summary>

- **What:** When a plan is saved from the AI Planner (`tripsApi.create`), only
  `destination, origin, dates, total_budget, estimated_cost, currency,
  planning_status, summary, itinerary, detailed_itinerary, budget_breakdown` are
  stored. The **flights, hotels, attractions, restaurants, weather, and
  transport** results are discarded.
- **Why:** The Trip model + `TripCreate` schema were scoped to the itinerary +
  budget for the foundation.
- **Impact:** The My Trips / Itineraries / Budget detail pages **cannot** show
  flight or hotel breakdowns — the data was never saved, only produced live in
  the planner run. Users perceive this as "missing breakdowns."
- **Resolution:** Add the fields to the SQLAlchemy `Trip` model, the `TripCreate`
  payload, and the save flow (mirror the shapes already typed in
  `frontend/src/lib/api.ts`: `FlightOption`, `HotelOption`, `PlaceOption`,
  `WeatherReport`, transport). Then the frontend can render persisted flights /
  stays / dining on the trip pages. Also verify `budget_breakdown` is actually
  populated at save time (it comes back `{}` when the budget agent yields no
  category split).

## TD-011 — Itinerary map + stay card need geo/stay data

- **What:** The Itineraries page shows an **abstract** "day route" (pins = the
  day's parsed stops) and omits the reference's floating **hotel card**.
- **Why:** Saved trips carry no per-stop coordinates and no stay/hotel field, so
  a real street map and a stay card would be fabricated.
- **Impact:** The right-hand visual is decorative rather than a real map; no
  per-day accommodation is shown.
- **Resolution:** Persist per-stop **coordinates** (lat/lng) on the detailed day
  plan (to swap the abstract route for a real map — pairs with TD-008 Directions)
  and a **stay/hotel** reference per trip/day (to add the hotel card). The
  frontend already has slots ready for both.

## TD-012 — Unwired `Conversation` model (Sprint 3 audit)

- **What:** `app/models/conversation.py` is defined and mapped (via `Trip` and
  `User` relationships) but never written to — no service/repo/endpoint populates
  it. Conversation *history* for trips is stored inline on `trips.revisions`
  instead.
- **Why:** Scaffolded in the DB foundation; superseded by the simpler inline
  revisions blob.
- **Impact:** An empty table + relationships that suggest a feature that isn't
  wired. Removing it now would require a destructive migration.
- **Resolution:** Either wire real per-message conversation persistence to it, or
  drop the model + table in a dedicated migration. Deferred from Block A to avoid
  a schema change during a hardening pass.

## TD-013 — Unused RBAC dependency scaffolding (Sprint 3 audit)

- **What:** `VerifiedUser` and `AdminUser` (`app/core/dependencies/auth.py`) and
  their underlying `get_current_verified_user` / `require_admin` are defined but
  no endpoint uses them.
- **Why:** Foundation for email-verification-gated and admin-only routes not yet
  needed by the MVP.
- **Impact:** Dead-but-harmless auth surface; implies capabilities that aren't
  exercised.
- **Resolution:** Keep as the intended hook for verification/admin gating, or
  remove if RBAC is dropped from scope. Left in place deliberately (security
  scaffolding, not risky dead code).

## TD-014 — Provider cache-key boilerplate duplication (Sprint 3 audit)

- **What:** Each provider (flights/hotels/weather/places) repeats the same
  `make_key(...) → cache.get_json → ... → cache.set_json` pattern.
- **Why:** Written per-provider for clarity.
- **Impact:** Low; a change to the caching strategy (e.g. cache-entry
  versioning) must touch every provider.
- **Resolution:** Optional `ProviderWithCache` mixin to centralize the
  get-or-compute-and-store flow. Deferred as a non-behavioral refactor.

## TD-015 — `destination-image.ts` calls Wikipedia directly (Sprint 3 audit)

- **What:** The frontend fetches Wikipedia REST thumbnails with a bare `fetch()`
  rather than through `lib/api.ts`.
- **Why:** It's a public, keyless, CORS-enabled endpoint unrelated to our API
  envelope/auth; routing it through `apiFetch` would be inappropriate (different
  base URL, no `APIResponse` wrapper, no auth needed).
- **Impact:** Minimal — no secret/token exposure; just architecturally distinct
  from our own API calls.
- **Resolution:** Acceptable as-is; if desired, wrap in a small typed
  `wikiImage()` helper to keep all `fetch()` calls named/testable.

## TD-016 — Pre-existing Black formatting drift (Sprint 3, Block B)

- **What:** `black --check` reports ~10 files that predate this sprint would be
  reformatted: `app/agents/flight/agent.py`, `app/agents/intake.py`,
  `app/api/v1/saved_places.py`, `app/api/v1/trips.py`,
  `app/repositories/saved_place.py`, `app/repositories/trip.py`,
  `app/services/trip.py`, `app/services/trip_reviser.py`,
  `tests/test_memory_service.py`, `tests/test_trip_from_plan.py`.
- **Why:** There are no commits yet, so CI's `black --check` has never actually
  run; the drift accumulated during earlier sprints (ruff, not black, was run).
  Ruff passes on all files — this is Black-specific wrapping.
- **Impact:** CI's formatting gate (`poetry run black --check .`) would fail on
  first run.
- **Resolution:** Run `black app tests` once in **Block E (CI/CD)** — a
  deterministic, behavior-preserving reformat — and verify the suite still
  passes. Deferred out of Block B to keep the testing changes scoped. (Files
  edited in Block A/B were already black-formatted individually.)

## TD-017 — Prompt-injection exposure is accepted (low) (Sprint 3, Block C)

- **What:** The traveller's free-text message is included in LLM prompts without
  sanitisation, so a user can attempt "ignore previous instructions"-style input.
- **Why it's low:** agents are **read-only** (no tool executes mutations from
  model output), memory is strictly **user-scoped** (can't read others' data),
  and the app never trusts model output for control flow — it's informational
  travel content only. Worst case is a user coaxing odd advice into *their own*
  itinerary.
- **Impact:** No data exfiltration or privilege path. Reputational only.
- **Resolution:** Accepted for this release. If desired later: strip common
  injection markers, cap message length, and log suspicious patterns for
  monitoring. Documented per ADR-S3.0-02.

## TD-018 — Rotate API keys shared during development (Sprint 3, Block C)

- **What:** The Gemini / Pinecone / Amadeus / positionstack keys in `backend/.env`
  were pasted into chat during development.
- **Why:** Convenience while wiring providers.
- **Impact:** Anyone who saw the chat could use those keys (billing/data risk).
  Note: `.env` is gitignored and was **never committed** (git history verified),
  so there is no repository leak — the exposure is chat-only.
- **Resolution:** **Owner action** — revoke/rotate each key in its provider
  console and update `backend/.env`. Not fixable in code.
