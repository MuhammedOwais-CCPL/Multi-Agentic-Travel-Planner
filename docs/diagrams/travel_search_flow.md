# Travel Search Flow — request to live results (Sprint 2.5)

End-to-end path of a planning request through the multi-agent graph, where each
specialist now reaches real providers via tools, and the frontend renders the
normalized results with Live/Estimated badges.

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant UI as Frontend (AI Planner)
    participant API as /planner/stream
    participant Sup as Supervisor
    participant Dest as Destination agent
    participant Fl as Flight agent
    participant Ho as Hotel agent
    participant Re as Restaurant agent
    participant We as Weather agent
    participant Bu as Budget agent
    participant Tools as Tools → Providers → APIs
    participant External as Booking site (Google Flights / Booking.com / Maps)

    User->>UI: describe trip
    UI->>API: POST {message, destination, dates, budget, currency}
    API->>Sup: PlanningRequest
    Sup-->>API: routing (agent team)
    par Parallel fan-out (Send)
        Dest->>Tools: place_search(category=attraction)
        Fl->>Tools: flight_search(route, dates)
        Ho->>Tools: hotel_search(destination, dates)
        Re->>Tools: place_search(category=restaurant)
        We->>Tools: weather(destination)
        Bu->>Tools: currency(convert total → trip currency)
    end
    Tools-->>API: normalized results (+ booking_url / maps_url)
    API-->>UI: SSE events + final result
    UI->>UI: render Trip tab (flights/stays/dining/attractions/weather/budget)
    User->>UI: click "Book" / "Map"
    UI->>External: redirect (prefilled with route/dates/place)
    Note over UI,External: Payment & ticketing happen on the external site
```

Each agent emits live execution events (timeline) and writes its normalized data
into `AgentResult.data`; the synthesizer assembles the final payload the UI reads.

## Booking (metasearch redirect model)

This is a travel **planner**, not a booking engine. Results carry a pure-function
deep link (`app/integrations/shared/booking.py`) to a real booking site, pre-filled
with the trip details. The external site handles payment, ticketing, and liability
— exactly how Google Flights / Kayak / Skyscanner work. Booking links work for
live *and* offline results (no network call), and hotel links carry a Booking.com
affiliate tag when `BOOKING_AFFILIATE_ID` is set (config-only, no code change).
```
