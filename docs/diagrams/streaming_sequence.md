# Streaming Sequence (SSE)

**Sprint:** 2.3 (Gemini Integration) · **Last updated:** 2026-06-30

The planner streams live execution events to the frontend via **Server-Sent
Events**. SSE (not WebSockets) because the flow is one-way server→client, works
over plain HTTP/proxies, and needs no bidirectional channel.

```mermaid
sequenceDiagram
    actor U as User
    participant FE as Frontend (streamPlan)
    participant API as POST /planner/stream
    participant SVC as PlannerService.stream
    participant Q as asyncio.Queue
    participant G as LangGraph (background task)

    U->>FE: Submit prompt
    FE->>API: POST (fetch, read stream)
    API->>SVC: stream(request)
    SVC->>G: create_task(run_planner) with sink→Q
    loop while running
        G-->>Q: emit ExecutionEvent (run/agent events)
        SVC-->>API: drain Q → SSE "event"
        API-->>FE: event: event\ndata: {...}
        FE->>FE: append to live timeline / agent status
    end
    G-->>SVC: final result
    SVC-->>API: SSE "final" (result + usage)
    API-->>FE: event: final\ndata: {...}
    FE->>U: render headline + budget
```

## Transport notes
- `Content-Encoding: identity` + `X-Accel-Buffering: no` prevent GZip/proxy
  buffering so events flush in real time (verified: events arrived +3s…+10s).
- Frontend uses `fetch` + `ReadableStream` (parses `event:`/`data:` frames),
  with a one-shot token refresh on 401.
