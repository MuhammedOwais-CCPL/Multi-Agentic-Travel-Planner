# Agents — Multi-Agent Foundation (Sprint 2.2)

A team of specialist AI agents orchestrated by a LangGraph supervisor. Built
**interface-first**: every agent implements the same `BaseAgent` contract, and
the LLM is accessed through an injected provider (swappable, testable).

## Layout

```
agents/
  base.py          # BaseAgent ABC: plan/execute/validate/summarize + run()
  schemas.py       # PlanningRequest, AgentResult, AgentPlan, ExecutionEvent
  domain.py        # normalized outputs (FlightOption, HotelOption, …)
  providers.py     # LLMProvider protocol + EchoLLMProvider (placeholder)
  context.py       # ExecutionContext (ids, provider, event sink)
  errors.py        # AgentError
  registry.py      # @register decorator + create_agent factory
  bootstrap.py     # imports all agents so they register
  graph.py         # LangGraph workflow (supervisor → fan-out → synthesize)
  supervisor/      # orchestrator (routing only)
  planner/ destination/ budget/ flight/ hotel/
  restaurant/ weather/ memory/ concierge/   # specialists
```

> **Structure note:** the sprint suggested `agent.py`/`prompt.py`/`tools.py`/
> `schemas.py` per agent. For this foundation (deterministic placeholders, no
> LLM/tools yet) each agent is consolidated into its package `__init__.py` with
> an inline `SYSTEM_PROMPT`; normalized output shapes are centralized in
> `domain.py`. This keeps the package lean now and splits cleanly later when
> real prompts/tools arrive. (See ADR-S2.2-02.)

## Adding an agent

1. Create `agents/<name>/__init__.py` with a `@register`ed `BaseAgent` subclass.
2. Add it to `bootstrap.py`.
3. (Optional) Teach the supervisor when to route to it.

## Constraints (this sprint)

No Gemini prompts, Pinecone, or external APIs — the orchestration framework
only. Agents emit deterministic, structured placeholders and **real** execution
events.
