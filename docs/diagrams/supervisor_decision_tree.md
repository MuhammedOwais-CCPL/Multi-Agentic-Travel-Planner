# Supervisor Decision Tree — Agent Routing

**Sprint:** 2.2 (Multi-Agent Foundation) · **Last updated:** 2026-06-30

The supervisor performs orchestration **only** — it chooses the agent team for a
request (with an explainable rationale) and never does specialists' work.
Routing is deterministic/keyword-based this sprint; swapping in LLM-based intent
later changes only `Supervisor.route()`.

```mermaid
flowchart TD
    R["PlanningRequest (message, destination, interests)"] --> CORE["Core team (always):<br/>planner · destination · budget · memory · concierge"]
    CORE --> D{"destination set OR<br/>'flight/fly/airfare'?"}
    D -- yes --> FL["+ flight"]
    D --> H{"destination set OR<br/>'hotel/stay/accommodation'?"}
    H -- yes --> HO["+ hotel"]
    H --> FD{"'food/restaurant/eat/<br/>dining/cuisine'?"}
    FD -- yes --> RE["+ restaurant"]
    FD --> W{"destination set OR<br/>'weather/season'?"}
    W -- yes --> WE["+ weather"]
    WE --> OUT["RoutingDecision(agents, rationale, details)"]

    OUT --> EVENT["emit SUPERVISOR_ROUTED"]
    EVENT --> FAN["fan out → run selected agents in parallel"]
```

## Example

Request: *"5 days in Kyoto, love food & art"* (destination = Kyoto, interests = food, art)
→ selects **all 9**: planner, destination, flight, hotel, restaurant, weather,
budget, memory, concierge — because a destination is set (flight/hotel/weather)
and a food interest is present (restaurant).

A vague request with no destination or keywords selects just the **core 5**.
