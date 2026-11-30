# API Integration Map (Sprint 2.5)

Which domains map to which external providers, the env var that activates each,
and the offline fallback used until a key is present.

```mermaid
flowchart LR
    subgraph Domains
        F[Flights]
        H[Hotels]
        P[Places<br/>restaurants/attractions]
        W[Weather]
        C[Currency]
        M[Maps foundation]
    end

    F -->|AMADEUS_API_KEY/SECRET| AMA[(Amadeus Self-Service<br/>flight-offers)]
    H -->|AMADEUS_API_KEY/SECRET| AMAH[(Amadeus Self-Service<br/>hotel-offers)]
    P -->|GOOGLE_MAPS_API_KEY| GP[(Google Places API New)]
    W -->|OPENWEATHER_API_KEY| OW[(OpenWeather)]
    C -->|no key needed| FX[(open.er-api.com)]
    M -->|GOOGLE_MAPS_API_KEY| GM[(Google Geocoding)]

    F -.no key.-> OFF1[Offline flights]
    H -.no key.-> OFF2[Offline hotels]
    P -.no key.-> OFF3[Offline places]
    W -.no key.-> OFF4[Offline weather]
    C -.endpoint down.-> OFF5[Offline FX table]
    M -.no key.-> OFF6[Offline geocoder]
```

## Activation matrix

| Domain | Live provider | Env var(s) | Cost | Fallback |
|---|---|---|---|---|
| Flights | Amadeus Self-Service | `AMADEUS_API_KEY`, `AMADEUS_API_SECRET` | Free test tier | Offline (deterministic) |
| Hotels | Amadeus Self-Service | (same as flights) | Free test tier | Offline |
| Places | Google Places (New) | `GOOGLE_MAPS_API_KEY` | Billing key (free credit) | Offline |
| Weather | OpenWeather | `OPENWEATHER_API_KEY` | Free tier | Offline |
| Currency | open.er-api.com | none (`EXCHANGE_RATE_BASE_URL`) | Free, no signup | Offline FX table |
| Maps | Google Geocoding | `GOOGLE_MAPS_API_KEY` | Billing key (free credit) | Offline geocoder |

Caching (Redis when `REDIS_URL` is set, else in-process) sits in front of every
live provider; TTL is `PROVIDER_CACHE_TTL_SECONDS`.
```
