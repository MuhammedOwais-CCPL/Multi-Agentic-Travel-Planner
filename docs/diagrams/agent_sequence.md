# Agent Sequence — A Planning Run

**Sprint:** 2.2 (Multi-Agent Foundation) · **Last updated:** 2026-06-30

End-to-end sequence of a `POST /api/v1/planner/run`, showing real execution
events emitted along the way.

```mermaid
sequenceDiagram
    actor U as User
    participant API as /planner/run
    participant SVC as PlannerService
    participant G as LangGraph
    participant SUP as Supervisor
    participant A as Specialist agents
    participant CTX as ExecutionContext (events)

    U->>API: POST {message, interests}
    API->>SVC: plan(request)
    SVC->>CTX: new context (execution_id, provider)
    SVC->>G: run_planner(request, ctx)
    G->>CTX: emit RUN_STARTED
    G->>SUP: route(request)
    SUP-->>G: selected agents + rationale
    G->>CTX: emit SUPERVISOR_ROUTED

    par parallel specialists (Send)
        G->>A: run() each selected agent
        A->>CTX: emit AGENT_STARTED
        Note over A: plan → execute → validate → summarize
        A->>CTX: emit AGENT_COMPLETED / AGENT_FAILED
        A-->>G: AgentResult (appended to results)
    end

    G->>G: synthesize(results) → final
    G->>CTX: emit RUN_COMPLETED
    G-->>SVC: final
    SVC-->>API: {execution_id, result, events}
    API-->>U: 200 (standard envelope)
```
