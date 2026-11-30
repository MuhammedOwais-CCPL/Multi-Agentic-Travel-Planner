# Agent Execution Flow — BaseAgent Lifecycle

**Sprint:** 2.2 (Multi-Agent Foundation) · **Last updated:** 2026-06-30

Every agent implements the same contract; `BaseAgent.run()` orchestrates the
lifecycle uniformly (timing, events, error handling) so all agents behave
consistently and stay swappable/testable.

```mermaid
flowchart TD
    Start(["run(request, ctx)"]) --> E0["emit AGENT_STARTED · start timer"]
    E0 --> P["plan() → AgentPlan"]
    P --> X["execute() → data (via injected provider/tools)"]
    X --> V["validate() → issues[]"]
    V --> Q{"issues?"}
    Q -- yes --> F["emit AGENT_FAILED<br/>AgentResult(status=FAILED, errors)"]
    Q -- no --> S["summarize() → text"]
    S --> C["emit AGENT_COMPLETED<br/>AgentResult(status=COMPLETED, data, duration)"]
    X -. raises .-> EX["catch → emit AGENT_FAILED<br/>AgentResult(status=FAILED)"]
    P -. raises .-> EX
    F --> End([return AgentResult])
    C --> End
    EX --> End
```

## The contract

```text
BaseAgent
 ├── plan(request, ctx)      -> AgentPlan          # decide steps
 ├── execute(plan, req, ctx) -> dict               # do the work
 ├── validate(data, ctx)     -> list[str]          # self-check (default: ok)
 └── summarize(data, ctx)    -> str                # explainable result
```

- LLM access is via the injected `LLMProvider` (Echo placeholder now; real model
  later) — never a direct SDK call inside an agent.
- `run()` is shared, so adding an agent means implementing three/four methods —
  no bespoke orchestration, timing, or error handling.
