# LLM Provider Architecture

**Sprint:** 2.3 (Gemini Integration) · **Last updated:** 2026-06-30

Agents never call a model SDK directly. They depend on the `LLMService`, which
depends on an `LLMProvider`. Swapping models = swapping the provider.

```mermaid
flowchart TD
    U[User] --> FE[Frontend]
    FE --> API[FastAPI /api/v1/planner]
    API --> SUP[LangGraph Supervisor]
    SUP --> AG[Specialist agents]
    AG --> SVC["LLMService<br/>(retries · timeout · token accounting · fallback)"]
    SVC --> IFACE["LLMProvider interface<br/>(complete · complete_structured · stream)"]
    IFACE --> GEM[GeminiProvider]
    IFACE --> ECHO[EchoProvider — offline fallback]
    IFACE -. future .-> OAI[OpenAI]
    IFACE -. future .-> CLA[Claude]
    GEM --> API2[Gemini API]
```

## Why
- **Model portability:** add OpenAI/Claude/DeepSeek/Llama/Mistral by implementing
  the provider; agents and the graph are untouched.
- **Testability:** inject Echo (offline) in tests — no network.
- **Cross-cutting concerns once:** retries/timeouts/token accounting live in the
  service, not duplicated per agent.

## Structured outputs
`complete_structured(prompt, schema, fallback)` asks Gemini for JSON validated
against a Pydantic schema (`response_schema`); on no-key/failure it returns the
agent's deterministic fallback so the graph always completes.
