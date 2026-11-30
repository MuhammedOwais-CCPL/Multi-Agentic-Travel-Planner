# LangGraph Graph — Multi-Agent Planner

**Sprint:** 2.2 (Multi-Agent Foundation) · **Last updated:** 2026-06-30

The planner is a LangGraph `StateGraph`. The supervisor routes; selected agents
run in parallel via the **Send** API and write into a reducer-merged `results`
channel; a synthesis node merges them into the final response.

```mermaid
flowchart TD
    START([START]) --> SUP["supervisor<br/>route() → selected agents"]
    SUP -- "Send(run_agent, agent) × N" --> RA["run_agent (parallel workers)"]
    RA --> SYN["synthesize<br/>merge results → final"]
    SYN --> END([END])

    subgraph Team["specialist agents (run_agent invokes by name)"]
        planner & destination & flight & hotel
        restaurant & weather & budget & memory & concierge
    end
    RA -.uses.- Team
```

## State channels (`PlannerState`)

| Channel | Type | Reducer | Notes |
|---|---|---|---|
| `request` | `PlanningRequest` | overwrite | the traveler's input |
| `selected` | `list[str]` | overwrite | supervisor's chosen team |
| `routing` | `dict` | overwrite | rationale + per-agent reasons |
| `results` | `list[AgentResult]` | **list concat** | each worker appends one |
| `final` | `dict` | overwrite | synthesized response |

## Key properties

- **Parallelism:** `Send` fans out selected agents into one super-step.
- **Isolation:** a failing agent returns a failed `AgentResult` (handled in
  `BaseAgent.run`) — the graph still completes.
- **Reusability:** the compiled graph is cached (`lru_cache`); the per-run
  `ExecutionContext` (provider + event sink) is passed via run `config`.
- **Swappable model:** agents call the injected provider, not a model SDK.
