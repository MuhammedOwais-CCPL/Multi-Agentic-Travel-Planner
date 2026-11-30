# Sprint 2.4 – Pinecone Memory & Personalization

---

# Sprint Overview

**Sprint ID:** Sprint 2.4

**Title:** Pinecone Memory & Personalization

**Estimated Duration:** 8–10 Hours

**Status:** Ready

---

# Required Reading

Review:

- Master Claude Code Guide
- Product Charter
- Sprint 2.2
- Sprint 2.3

Understand the LangGraph architecture before implementing memory.

---

# Sprint Goal

Transform the AI Travel Planner from a stateless assistant into a personalized travel companion with long-term memory.

Integrate Pinecone as the vector database while keeping PostgreSQL as the authoritative data store.

Memory should improve recommendations, planning, and user experience over time.

---

# Memory Philosophy

Treat memory as multiple domains rather than a single collection.

Implement separate memory types:

- Conversation Memory
- User Preference Memory
- Trip Memory
- Destination Memory
- Booking Memory (foundation only)
- Agent Working Memory (temporary)

Each type should have its own lifecycle and retrieval strategy.

---

# Phase 1 – Pinecone Integration

Integrate the official Pinecone SDK.

Configuration must use environment variables.

Do not hardcode API keys or index names.

Support multiple environments (development, staging, production).

---

# Phase 2 – Embedding Layer

Create an embedding service.

Requirements:

- Centralized embedding generation
- Batch embedding support
- Retry logic
- Error handling
- Rate limit handling
- Configurable embedding model

Do not allow agents to generate embeddings directly.

---

# Phase 3 – Memory Service

Create:

backend/app/services/memory/

Suggested structure:

memory/
    manager.py
    retriever.py
    summarizer.py
    embeddings.py
    schemas.py
    utils.py

This layer should orchestrate all memory operations.

---

# Phase 4 – Pinecone Provider

Create:

backend/app/integrations/pinecone/

Include:

base.py

client.py

provider.py

factory.py

schemas.py

exceptions.py

The provider should expose:

Store

Update

Delete

Query

Namespace management

Health checks

---

# Phase 5 – Namespace Strategy

Each user must have isolated memory.

Recommended structure:

user_id

↓

conversation_id

↓

memory_type

Never mix memory between users.

Document namespace decisions.

---

# Phase 6 – Memory Models

Implement models for:

Conversation Memory

User Preference Memory

Trip Memory

Destination Memory

Each memory object should include:

ID

User ID

Conversation ID (if applicable)

Memory Type

Source

Embedding Reference

Metadata

Created At

Updated At

PostgreSQL stores metadata.

Pinecone stores vectors.

---

# Phase 7 – Memory Lifecycle

Implement:

Creation

Retrieval

Update

Summarization

Expiration (where appropriate)

Deletion

Document each lifecycle.

---

# Phase 8 – LangGraph Integration

Integrate memory into LangGraph.

Before agent execution:

Retrieve relevant memories.

After execution:

Store new knowledge.

Agents should never interact with Pinecone directly.

Only the Memory Service should communicate with Pinecone.

---

# Phase 9 – Personalization

Agents should begin using retrieved memories.

Examples:

Favorite airlines

Preferred budget

Favorite cuisines

Preferred hotels

Travel pace

Past destinations

Avoid repeating previous recommendations unnecessarily.

---

# Phase 10 – Conversation Summaries

Long conversations should be summarized automatically.

Store summaries in PostgreSQL.

Generate embeddings for summaries.

Maintain conversation continuity.

---

# Phase 11 – Retrieval Strategy

Implement semantic search.

Support:

Top-K retrieval

Similarity threshold

Metadata filtering

Recency weighting

User isolation

Hybrid retrieval preparation

Document retrieval strategy.

---

# Phase 12 – Explainability

When memories influence responses,

return a user-safe explanation such as:

"Based on your previous trips to Japan..."

Never expose raw embeddings or hidden reasoning.

---

# Phase 13 – Frontend Integration

Update the dashboard.

Create a new:

Travel Memory section.

Display:

Remembered preferences

Recent memories

Saved travel insights

Conversation summaries

Allow users to delete memories.

Do not expose technical details.

---

# Phase 14 – Performance

Implement:

Embedding cache

Batch writes

Lazy retrieval

Efficient namespace queries

Connection pooling

Optimize for latency.

---

# Phase 15 – Testing

Test:

Embedding generation

Pinecone connectivity

Memory creation

Memory retrieval

Namespace isolation

Conversation summarization

Agent retrieval

Frontend rendering

Failure handling

---

# Phase 16 – Documentation

Update:

PROJECT_STATE.md

AI_CONTEXT.md

ARCHITECTURE_DECISIONS.md

DEVELOPMENT_JOURNAL.md

Document:

Memory architecture

Namespace strategy

Retrieval strategy

Summarization

Future scalability

---

# Diagrams

Generate Mermaid diagrams:

memory_architecture.md

pinecone_flow.md

memory_lifecycle.md

semantic_search.md

---

# Constraints

Do NOT implement:

Flight APIs

Hotel APIs

Google Places

Booking APIs

Payment systems

These belong to later sprints.

---

# Acceptance Criteria

✓ Pinecone integrated

✓ Embedding service created

✓ Memory service implemented

✓ Namespace isolation complete

✓ LangGraph retrieves memory

✓ Memories stored after execution

✓ Personalization working

✓ Frontend memory section complete

✓ Tests pass

✓ Documentation updated

---

# Manual Testing

Provide:

Pinecone connection test

Embedding generation test

Semantic search test

Namespace isolation test

Conversation summary test

Memory deletion test

Frontend verification

Expected results

---

# Learning Section

Explain:

1. Why PostgreSQL and Pinecone are both required.
2. Why vector databases are different from relational databases.
3. How semantic search works.
4. Why namespace isolation is critical.
5. How memory improves agent quality.
6. How summaries reduce token usage.
7. How this prepares the project for travel APIs.

---

# Architectural Reflection

Discuss:

Did the implementation follow the Engineering Handbook?

Were shortcuts taken?

How scalable is the memory layer?

Can another vector database replace Pinecone easily?

Would anything be redesigned?

---

# Sprint Deliverables

Provide:

1. Summary
2. Folder Structure
3. Files Created
4. Files Modified
5. Packages Installed
6. Memory Architecture
7. Pinecone Integration
8. Test Results
9. Screenshots
10. Remaining Work

Do not proceed to Sprint 2.5 until approval is given.