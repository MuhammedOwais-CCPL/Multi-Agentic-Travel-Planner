# Sprint 2.3 – Gemini Integration & Intelligent Agent Execution

---

# Sprint Overview

**Sprint ID:** Sprint 2.3

**Title:** Gemini Integration & Intelligent Agent Execution

**Estimated Duration:** 8–10 Hours

**Status:** Ready

---

# Required Reading

Review:

- Master Claude Code Guide
- Product Charter
- Sprint 2.1
- Sprint 2.2

Do not redesign the agent architecture.

Reuse the LangGraph orchestration.

---

# Sprint Goal

Transform the existing LangGraph agents into intelligent agents powered by Google's Gemini models.

This sprint must not tightly couple agents to Gemini.

Instead, build a provider abstraction that allows future LLM providers to be swapped with minimal changes.

---

# Architecture Philosophy

Implement the following layered architecture:

User

↓

Frontend

↓

FastAPI

↓

LangGraph Supervisor

↓

Specialist Agents

↓

LLM Service

↓

LLM Provider Interface

↓

Gemini Provider

↓

Gemini API

Agents must never call Gemini directly.

---

# Phase 1 – Review Existing Agent Framework

Review:

- LangGraph graph
- Supervisor
- Specialist agents
- Shared agent interfaces
- Execution context
- Logging

Reuse existing architecture.

---

# Phase 2 – Configure Gemini

Integrate the official Google Generative AI SDK.

Use the Gemini API key from environment variables.

Do not hardcode secrets.

Support multiple environments.

---

# Phase 3 – Create LLM Provider Layer

Create:

backend/app/integrations/llm/

Suggested structure:

llm/
    base.py
    provider.py
    gemini.py
    factory.py
    exceptions.py
    schemas.py

Responsibilities:

- Unified request interface
- Unified response interface
- Error handling
- Retry logic
- Timeouts
- Token accounting

Document the architecture.

---

# Phase 4 – Prompt Management

Separate prompts from business logic.

Each agent should maintain its own prompt templates.

Implement:

- System prompts
- Task prompts
- Structured prompt builders
- Prompt version identifiers

Avoid inline prompt strings.

---

# Phase 5 – Structured Outputs

Require Gemini to return structured responses.

Use Pydantic models.

Validate all responses.

Retry or fail gracefully on invalid outputs.

Do not rely on free-form text.

---

# Phase 6 – Agent Intelligence

Connect:

Planner Agent

Destination Agent

Budget Agent

Hotel Agent

Flight Agent

Restaurant Agent

Weather Agent

Memory Agent

Each agent should use the LLM service through the provider interface.

---

# Phase 7 – Tool Calling Foundation

Prepare support for tools.

Define interfaces for:

Flight Search Tool

Hotel Search Tool

Restaurant Search Tool

Weather Tool

Currency Tool

Do not integrate external APIs yet.

Prepare architecture only.

---

# Phase 8 – Streaming

Implement streaming responses.

Support:

Server-Sent Events (SSE) or WebSockets (choose one and justify the decision).

Frontend should display streamed responses naturally.

Streaming should integrate with LangGraph execution.

---

# Phase 9 – Explainability

Each agent should return:

- Reasoning summary (safe for display)
- Confidence score (if appropriate)
- Sources used (when available)
- Execution duration
- Tool usage summary

Do not expose hidden chain-of-thought.

Only expose concise execution summaries suitable for users.

---

# Phase 10 – Error Handling

Handle:

Gemini downtime

Rate limiting

Invalid responses

Timeouts

Network failures

Retry strategies

Graceful degradation

User-friendly error messages

---

# Phase 11 – Cost & Token Monitoring

Track:

Prompt tokens

Completion tokens

Estimated cost (where possible)

Model name

Latency

Store execution metrics for future analytics.

---

# Phase 12 – Frontend Integration

Update the AI workspace.

Display:

Streaming responses

Agent execution timeline

Agent completion indicators

Typing indicators

Progress messages

Graceful error states

---

# Phase 13 – Testing

Test:

Gemini connectivity

Prompt generation

Structured outputs

Streaming

Agent execution

Failure handling

Retry logic

Frontend rendering

Document test coverage.

---

# Phase 14 – Documentation

Update:

PROJECT_STATE.md

AI_CONTEXT.md

ARCHITECTURE_DECISIONS.md

DEVELOPMENT_JOURNAL.md

Document:

LLM provider architecture

Prompt strategy

Streaming design

Structured output approach

Future provider compatibility

---

# Diagrams

Generate Mermaid diagrams:

llm_provider_architecture.md

streaming_sequence.md

agent_prompt_flow.md

provider_factory.md

---

# Constraints

Do NOT implement:

Pinecone

Flight APIs

Hotel APIs

Google Places

Booking APIs

Live weather APIs

These belong to later sprints.

---

# Acceptance Criteria

✓ Gemini integrated

✓ Provider abstraction complete

✓ Structured outputs implemented

✓ Streaming responses working

✓ Agent prompts separated

✓ Token monitoring implemented

✓ Error handling complete

✓ Frontend streaming integrated

✓ Tests pass

✓ Documentation updated

---

# Manual Testing

Provide:

Gemini connectivity test

Streaming test

Prompt validation test

Structured output validation

Failure simulation

Retry verification

Frontend streaming verification

Expected results

---

# Learning Section

Explain:

1. Why an LLM provider abstraction was created.
2. Why structured outputs improve reliability.
3. Why prompts should be versioned.
4. How streaming improves UX.
5. How this architecture supports multiple LLM providers.
6. How token monitoring helps production systems.
7. How this prepares the project for Pinecone and external tools.

---

# Architectural Reflection

Discuss:

Did the implementation follow the Engineering Handbook?

Were shortcuts taken?

What technical debt remains?

How easy would it be to replace Gemini with another model?

How scalable is the LLM layer?

---

# Sprint Deliverables

Provide:

1. Summary
2. Folder Structure
3. Files Created
4. Files Modified
5. Packages Installed
6. Provider Architecture
7. Prompt Strategy
8. Test Results
9. Screenshots
10. Remaining Work

Do not proceed to Sprint 2.4 until approval is given.