# Agent Prompt Flow

**Sprint:** 2.3 (Gemini Integration) · **Last updated:** 2026-06-30

How an agent turns a request into a structured result using the versioned Prompt
Registry and the LLM service.

```mermaid
flowchart TD
    REQ[PlanningRequest] --> TASK["agent._task_prompt(request)<br/>(compact task from structured fields)"]
    NAME["agent.name"] --> REG["Prompt Registry<br/>load_prompt(name) → vN.md"]
    REG --> SYS[system prompt + metadata]
    TASK --> CALL["LLMService.complete_structured(prompt, schema, system, fallback)"]
    SYS --> CALL
    SCHEMA["domain schema (e.g. DestinationSuggestion)"] --> CALL
    CALL --> Q{provider enabled?}
    Q -- no/echo --> FB["fallback() deterministic instance"]
    Q -- yes --> GEM["Gemini structured output (response_schema)"]
    GEM -- invalid/error --> FB
    GEM -- valid --> DATA[validated Pydantic model]
    FB --> DATA
    DATA --> OUT["AgentResult.data (model_dump)"]
```

## Prompt Registry
`backend/app/prompts/<agent>/vN.md` — each file carries metadata (version,
purpose, inputs, outputs, last_modified, models) + the system-prompt body.
`load_prompt(agent, version?)` resolves the latest (or pinned) version, cached.
Updates are traceable and per-agent versioned.
