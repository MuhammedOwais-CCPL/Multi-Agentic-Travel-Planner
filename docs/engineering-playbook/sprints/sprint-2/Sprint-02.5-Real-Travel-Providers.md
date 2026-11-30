# Sprint 2.5 – Real Travel Providers & Tool Integration

---

# Sprint Overview

**Sprint ID:** Sprint 2.5

**Title:** Real Travel Providers & Tool Integration

**Estimated Duration:** 10–12 Hours

**Status:** Ready

---

# Sprint Goal

Connect the AI Travel Planner to real-world travel information.

This sprint must replace placeholder data with live provider integrations wherever practical.

When a provider requires a paid subscription or commercial approval, implement the provider abstraction, document the limitation, recommend alternatives, and ensure the rest of the system remains functional.

Do not introduce mock business data unless absolutely unavoidable.

---

# Design Philosophy

Treat every external service as replaceable.

Never allow LangGraph agents to call external APIs directly.

All integrations must pass through:

Agent

↓

Tool

↓

Provider

↓

External API

This keeps the system modular and testable.

---

# Phase 1 – Review Existing Architecture

Review:

- LangGraph agents
- Tool interfaces
- Provider abstractions
- Memory integration
- Frontend workspace

Reuse existing architecture.

---

# Phase 2 – Integration Layer

Create:

backend/app/integrations/

Suggested structure:

integrations/
    flights/
    hotels/
    places/
    weather/
    maps/
    currency/
    shared/

Each provider should expose a common interface.

---

# Phase 3 – Flight Integration

Preferred Provider:

Amadeus Self-Service APIs

Implement:

- Flight search
- Flight offers
- Airport lookup
- Airline normalization

If API limitations prevent implementation:

- Explain the limitation
- Implement provider abstraction
- Recommend the best alternative
- Keep the interface unchanged

---

# Phase 4 – Hotel Integration

Evaluate:

Amadeus Hotels

Hotelbeds (if practical)

Other developer-friendly hotel providers

Requirements:

Search hotels

Availability

Pricing

Amenities

Ratings

Images

Normalized responses

Document any limitations.

---

# Phase 5 – Places Integration

Preferred:

Google Places API

Support:

Restaurants

Tourist Attractions

Museums

Parks

Shopping

Ratings

Photos

Opening Hours

Coordinates

Normalize responses.

---

# Phase 6 – Weather Integration

Integrate:

OpenWeather

Retrieve:

Current weather

Forecast

Travel advice

Packing suggestions

Timezone

---

# Phase 7 – Maps Integration

Prepare:

Google Maps

Support:

Coordinates

Routes

Distance

Travel time

Future itinerary visualization

---

# Phase 8 – Currency Integration

Integrate a free exchange-rate provider.

Support:

Currency conversion

Budget normalization

Multi-currency trips

Historical exchange rates (if supported)

---

# Phase 9 – Tool Layer

Create tools for:

Flight Tool

Hotel Tool

Restaurant Tool

Weather Tool

Currency Tool

Destination Tool

Tools should translate LangGraph requests into provider requests.

---

# Phase 10 – Agent Integration

Connect:

Planner Agent

Flight Agent

Hotel Agent

Restaurant Agent

Weather Agent

Budget Agent

Destination Agent

Agents should call tools, never providers.

---

# Phase 11 – Frontend

Update dashboard.

Display:

Real Flights

Real Hotels

Real Restaurants

Real Attractions

Weather

Maps (foundation)

Currency

Gracefully handle missing data.

---

# Phase 12 – Error Handling

Handle:

Provider downtime

Rate limits

Quota exceeded

Authentication failures

Timeouts

Partial failures

Fallback strategies

Document behavior.

---

# Phase 13 – Caching

Implement:

Redis caching

TTL strategies

Duplicate request prevention

Cache invalidation

Provider-specific caching rules

Document decisions.

---

# Phase 14 – Performance

Optimize:

Parallel provider calls

Connection reuse

Async requests

Timeout configuration

Retry strategies

---

# Phase 15 – Testing

Test:

Flight search

Hotel search

Restaurant lookup

Weather retrieval

Currency conversion

Caching

Error handling

Frontend rendering

Document all results.

---

# Phase 16 – Documentation

Update:

PROJECT_STATE.md

AI_CONTEXT.md

ARCHITECTURE_DECISIONS.md

DEVELOPMENT_JOURNAL.md

Document:

Provider architecture

Normalization strategy

Caching

Fallback behavior

API limitations

---

# Diagrams

Generate Mermaid diagrams:

provider_architecture.md

tool_execution.md

travel_search_flow.md

api_integration_map.md

---

# Constraints

Do not hardcode API keys.

Never expose secrets.

Use environment variables.

Prefer official SDKs.

If a provider is unavailable, document why and implement the surrounding architecture so another provider can be substituted with minimal changes.

---

# Acceptance Criteria

✓ Real flight provider integrated

✓ Real hotel provider integrated (or abstraction with documented limitation)

✓ Google Places integrated

✓ OpenWeather integrated

✓ Currency provider integrated

✓ Tool layer complete

✓ Agents using tools

✓ Frontend displays live data

✓ Redis caching operational

✓ Tests pass

✓ Documentation updated

---

# Manual Testing

Provide:

Flight search example

Hotel search example

Restaurant lookup

Weather query

Currency conversion

Provider failure simulation

Redis cache verification

Frontend verification

Expected results

---

# Learning Section

Explain:

1. Why provider abstractions matter.
2. Why agents should never call APIs directly.
3. How normalization simplifies development.
4. How caching improves performance.
5. How provider failures are handled.
6. How live travel data improves AI planning.
7. How additional providers can be added later.

---

# Architectural Reflection

Discuss:

Were any provider limitations encountered?

What alternatives were chosen?

Is the architecture provider-independent?

How easy would it be to replace Amadeus?

How scalable is the integration layer?

---

# Sprint Deliverables

Provide:

1. Summary
2. Folder Structure
3. Integrations Added
4. Tools Added
5. APIs Connected
6. Environment Variables
7. Test Results
8. Screenshots
9. Known Limitations
10. Remaining Work

Do not proceed to the next sprint until approval is given.