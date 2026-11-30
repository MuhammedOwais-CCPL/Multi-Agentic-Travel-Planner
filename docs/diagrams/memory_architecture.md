# Memory Architecture

**Sprint:** 2.4 (Pinecone Memory & Personalization) · **Last updated:** 2026-06-30

Multiple memory domains → Embedding Service → vector store → semantic retrieval →
agents. PostgreSQL is authoritative for metadata; the vector store holds vectors.

```mermaid
flowchart TD
    U[User]
    U --> CM[Conversation memory]
    U --> PM[Preference memory]
    U --> TM[Trip memory]
    CM --> MS[MemoryService]
    PM --> MS
    TM --> MS
    MS --> EMB[Embedding Service<br/>gemini-embedding-001 · 768d]
    EMB --> VS["Vector store<br/>(Pinecone | in-memory)"]
    MS --> PG[(PostgreSQL<br/>memory_records — authoritative)]
    VS --> RET[Semantic Retrieval]
    RET --> AG[LangGraph agents<br/>personalized prompts]
    AG -. store after .-> MS
```

## Split of responsibilities
| Concern | Store |
|---|---|
| Metadata (list/delete, who/when/type) | PostgreSQL (`memory_records`) |
| Embedding vectors + similarity search | Vector store (Pinecone / in-memory) |

Shared `vector_id` links a Postgres row to its vector. Agents never touch the
vector store directly — only the Memory Service does.

## Per-user isolation
Vectors are stored under namespace `user::{user_id}`; Postgres rows are filtered
by `user_id`. Memories never cross users.
