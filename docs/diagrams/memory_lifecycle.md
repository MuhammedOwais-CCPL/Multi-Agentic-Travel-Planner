# Memory Lifecycle

**Sprint:** 2.4 (Pinecone Memory & Personalization) · **Last updated:** 2026-06-30

```mermaid
stateDiagram-v2
    [*] --> Created: planner stores trip + preferences (store-after)
    Created --> Retrieved: recalled before a future run (semantic search)
    Retrieved --> Influencing: injected into agent prompts (personalization)
    Influencing --> Created: new memories from the run
    Created --> Deleted: user deletes in Travel Memory
    Deleted --> [*]
```

## Where each step happens
- **Create:** `PlannerService._store` after a run → `MemoryService.remember`
  (PostgreSQL row + vector). Also via summaries (`ConversationSummarizer`).
- **Retrieve:** `PlannerService._retrieve` before a run → `MemoryService.recall`
  → `PlanningRequest.memory_context`.
- **Influence:** agents' `_task_prompt` includes `memory_context` →
  "Known about this traveler …" → Gemini personalizes.
- **Delete:** `DELETE /api/v1/memory/{id}` → remove Postgres row + vector.
- **Expiration:** `agent_working` memories are transient by design (future:
  TTL/pruning).

## User-safe explainability
When memory shapes a result, the UI/agents surface phrasing like *"Based on your
saved preferences…"* — never raw vectors or hidden chain-of-thought.
