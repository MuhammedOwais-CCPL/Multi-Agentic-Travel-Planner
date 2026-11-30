# Gap Analysis — Implementation vs. Charter / Playbook / Sprints 1.1–2.5

**Date:** 2026-06-30
**Method:** Parallel evidence-based audit of the codebase against PRODUCT_CHARTER, the
Master Engineering Guide (ENG-000), Phase-00, and every sprint spec (1.1→2.5).

## Overall verdict

Engineering scaffolding is strong and faithful: layered API→service→repository→DB,
agent interface (`BaseAgent`), LLM/provider abstractions, prompt registry, memory/Pinecone
layer, real providers with `is_live`/`source` labelling + offline fallbacks, env-driven config,
CORS, structured logging, centralized errors, and per-sprint diagrams. **Gaps concentrate at
the product-capability layer**, not the plumbing: generated trips are never persisted, several
publicly-advertised "differentiators" have no implementation, and there are no frontend tests.

---

## Prioritized gaps

### 🔴 Critical

| # | Gap | Evidence | Resolution |
|---|-----|----------|-----------|
| C1 | **Generated trips are never persisted.** Charter MVP promises personalized itineraries + saved trips/budget; `Trip`/`Budget`/`Conversation` models exist but are never written; no `TripRepository`/service/endpoints; `/trips` `/itineraries` `/saved` pages have no real data. | `app/models/{trip,budget}.py` exist; no `session.add(Trip(...)`; `api/v1/router.py` mounts only auth/planner/memory | Add `TripRepository` + `TripService` + `/api/v1/trips` CRUD; persist planner output; back `/trips` with real data. |
| C2 | **Fabricated capability claims (golden-rule #1 violation).** Landing advertises "What-if simulator", "Trip Health Score", "Real-time replanning", "Plan together" as live features; none exist. | `frontend/src/components/landing/features.tsx` | Reword to real capabilities (or mark clearly as roadmap); implement Trip Health Score as the one tractable item. |

### 🟠 High

| # | Gap | Evidence | Resolution |
|---|-----|----------|-----------|
| H1 | **No frontend tests at all** (required by ENG-000, Sprint 1.4 Phase 12, Sprint 2.1 Phase 14). | no `*.test.*` under `frontend/`; no test runner in `package.json` | Add Vitest + React Testing Library, a `test` script, smoke tests, CI gate. |
| H2 | **No user profile/preferences API.** `UserPreference` model unused; `/profile` `/settings` are shells. | `api/v1/` has only auth/planner/memory; no preferences repo/endpoint | Add preferences repository + `/api/v1/profile` GET/PUT; wire Settings page. |
| H3 | **No conflict-resolution / explainable reconciliation.** Charter + landing promise agents that debate and a planner that resolves conflicts; supervisor is keyword routing, graph is fan-out→synthesize with no trade-off reconciliation. | `agents/supervisor/__init__.py`; `agents/graph.py` | Enhance the synthesize step to reconcile budget/preference/weather trade-offs with an explainable rationale. |
| H4 | **Premium trip cards not bound to live data.** Live data renders inline in the planner, but the image-rich `trip/cards.tsx` components are only used with mock props in the preview gallery. | `components/trip/cards.tsx` used only in `trips/preview/page.tsx` | Wire the rich cards to live planner data (or confirm inline rendering + connect cards). |
| H5 | **Agent roster / layout deviations undocumented.** Phase-00 lists Activity, Booking-Coordinator, Conflict-Resolver, Recommendation, RAG-Manager agents; implementation consolidates these. Sprint 2.2 Phase 3 per-agent file layout not followed (centralized prompts/tools/schemas instead). | `agents/bootstrap.py`; agent folders | Record explicit ADRs for the consolidations (golden-rule #7). |

### 🟡 Medium / 🟢 Low (deferred to polish phase, after Critical/High)

- M1 Weather not fed back into itinerary (weather-aware planning is report-only).
- M2 Security headers: no HSTS/CSP (`core/middleware/security_headers.py`).
- M3 Password-strength feedback + complexity rule absent.
- M4 Auth pages lack the Framer-Motion polish of the landing.
- L1 Stale docstrings (`services/memory/manager.py`, `embeddings.py`, `agents/memory`).
- L2 Embedding provider claims retry/backoff but has none.
- L3 Conversation summarizer implemented but unwired (dead code).
- L4 Docs drift: vector-DB "TBD", positionstack + frontend redesign not in living docs.
- L5 Missing UI primitives (Alert), right-utility-panel slot, Form abstraction.
- L6 Readiness cache reported by config (not pinged); refresh-token jti blacklist not implemented (stateless by design).

---

## This sprint's scope

Per direction: **resolve all Critical and High (C1–C2, H1–H5) before any polish/optimization.**
Medium/Low items are catalogued above for the subsequent polish pass.

## Resolution log

- **Critical/High (C1–C2, H1–H5):** ✅ resolved (ADRs S2.6-01..06).
- **Medium/Low:** ✅ resolved in the completion sweep —
  M1 weather-aware synthesis (weather folded into the final plan);
  M2 HSTS + CSP (production) in `security_headers.py`;
  M3 password complexity (backend rule) + frontend strength meter;
  M4 auth-page Framer-Motion entrance;
  L1 stale docstrings corrected; L2 embedding retry/backoff;
  L3 conversation summarizer wired into store-after;
  L4 docs drift fixed (Pinecone resolved, positionstack, redesign; TD-001/003 closed);
  L5 Alert primitive + app-shell utility-panel slot;
  L6 `/ready` Redis ping (jti revocation tracked as TD-007 — "blacklist-ready" by design);
  2.3 execution-metrics persistence (`execution_metrics` table) + LLM cost estimate;
  2.4 `memory_records.meta` + `expires_at` columns.
