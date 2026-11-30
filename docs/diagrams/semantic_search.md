# Semantic Search & Retrieval Strategy

**Sprint:** 2.4 (Pinecone Memory & Personalization) · **Last updated:** 2026-06-30

How a natural-language query becomes relevant, user-isolated memories.

```mermaid
flowchart TD
    Q[Query text] --> QE["EmbeddingService.embed_query<br/>(task_type=RETRIEVAL_QUERY)"]
    QE --> V["VectorStore.query(namespace=user::id)"]
    NS[user namespace] --> V
    F["metadata filter<br/>(memory_type, conversation)"] --> V
    V --> TOPK[top-K by cosine similarity]
    TOPK --> TH[similarity threshold]
    TH --> HITS[MemoryHit list]
    HITS --> CTX[personalization context → agent prompts]
```

## Strategy
- **Top-K** (`MEMORY_TOP_K`, default 5) by cosine similarity.
- **User isolation:** query is always namespace-scoped to `user::{user_id}`.
- **Metadata filtering:** by `memory_type` (e.g. preferences only) / conversation.
- **Query vs document embeddings:** distinct task types for better retrieval.
- **Recency / hybrid:** Postgres `created_at` enables recency weighting; hybrid
  (keyword + vector) is a documented future extension.
- **Threshold:** `MEMORY_SIMILARITY_THRESHOLD` filters weak matches.
