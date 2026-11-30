# Tool Execution — live→offline fallback (Sprint 2.5)

How a single tool call resolves, including caching and graceful degradation.
`call_with_fallback` runs the primary provider and, on any typed `ProviderError`,
transparently retries the same operation against the offline provider.

```mermaid
sequenceDiagram
    autonumber
    participant Ag as Agent
    participant Tool as Tool
    participant Pri as Primary provider (live)
    participant Cache as Response cache
    participant API as External API
    participant Off as Offline provider

    Ag->>Tool: run(normalized input)
    Tool->>Pri: op(primary)
    Pri->>Cache: get_json(key)
    alt cache hit
        Cache-->>Pri: cached payload
        Pri-->>Tool: normalized result (is_live=true)
    else cache miss
        Pri->>API: HTTP request (timeout + retries)
        alt success
            API-->>Pri: payload
            Pri->>Cache: set_json(key, ttl)
            Pri-->>Tool: normalized result (is_live=true)
        else ProviderError (auth/rate-limit/timeout/5xx/bad body)
            API-->>Pri: error
            Pri-->>Tool: raises ProviderError
            Tool->>Off: op(offline)
            Off-->>Tool: estimated result (is_live=false)
        end
    end
    Tool-->>Ag: normalized result (+ source, is_live)
```

The agent receives the **same normalized shape** whether the data came from a
live API, the cache, or the offline fallback — it only reads `is_live`/`source`
to label provenance.
```
