# Provider Architecture (Sprint 2.5)

Every external travel service is reached through the same four-layer contract.
Agents never call a vendor SDK or HTTP API directly — they call a **tool**, which
calls a **provider**, which calls the **external API**. Swapping a vendor only
changes the provider; tools, agents, graph, and frontend are untouched.

```mermaid
flowchart TD
    A[LangGraph Agent] --> T[Tool Interface Layer]
    T --> P[Provider Layer]
    P --> X[External API]

    subgraph Tools["Tool layer (app/agents/tools)"]
        FT[FlightSearchTool]
        HT[HotelSearchTool]
        PT[PlaceSearchTool]
        WT[WeatherTool]
        CT[CurrencyTool]
    end

    subgraph Providers["Provider layer (app/integrations)"]
        direction TB
        FP[FlightProvider] --> FAM[Amadeus] & FOFF[Offline]
        HP[HotelProvider] --> HAM[Amadeus] & HOFF[Offline]
        PP[PlaceProvider] --> GPL[Google Places] & OSM[OpenStreetMap free/no-card] & POFF[Offline]
        WP[WeatherProvider] --> OW[OpenWeather] & WOFF[Offline]
        CP[CurrencyProvider] --> ERA[open.er-api.com] & COFF[Offline]
    end

    FT --> FP
    HT --> HP
    PT --> PP
    WT --> WP
    CT --> CP

    FAM --> AMA[(Amadeus Self-Service)]
    HAM --> AMA
    GPL --> GAPI[(Google Places API)]
    OSM --> OSMAPI[(Overpass + Nominatim)]
    OW --> OWAPI[(OpenWeather API)]
    ERA --> FXAPI[(open.er-api.com)]
```

## Key properties

- **Replaceable vendors.** Each domain has a `*Provider` interface; live and
  offline implementations satisfy it. A factory picks the live one when its key
  is configured, else the offline one.
- **Offline fallback everywhere.** Tools wrap a primary + an offline provider and
  degrade automatically on any `ProviderError`, so the app is fully functional
  with zero keys. Data carries `is_live` so the UI labels it Live vs Estimated.
- **Shared infrastructure** (`app/integrations/shared`): typed error hierarchy,
  a resilient async HTTP client (timeout + retry + status→error mapping), a
  Redis/in-memory response cache, and one shared Amadeus OAuth client reused by
  flights + hotels.
```
