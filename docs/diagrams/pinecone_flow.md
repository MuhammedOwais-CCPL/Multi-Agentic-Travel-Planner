# Pinecone Flow

**Sprint:** 2.4 (Pinecone Memory & Personalization) · **Last updated:** 2026-06-30

How a memory is embedded and stored/queried via the vector store. Pinecone is
used when `PINECONE_API_KEY` is set; otherwise an in-memory store (same
interface) is used so everything runs offline.

```mermaid
sequenceDiagram
    participant MS as MemoryService
    participant E as EmbeddingService (Gemini)
    participant V as VectorStore (Pinecone/in-memory)
    participant PG as PostgreSQL

    Note over MS: remember(user, type, content)
    MS->>E: embed_documents([content])
    E-->>MS: vector (768d)
    MS->>V: upsert(namespace=user::id, {id, vector, metadata})
    MS->>PG: INSERT memory_records (vector_id = id)

    Note over MS: recall(user, query)
    MS->>E: embed_query(query)
    E-->>MS: query vector
    MS->>V: query(namespace=user::id, vector, top_k, filter)
    V-->>MS: matches (id, score, metadata)
    MS-->>MS: MemoryHit[]
```

## Provider selection (factory)
```mermaid
flowchart LR
    S[Settings] --> Q{PINECONE_API_KEY?}
    Q -- yes --> P[PineconeVectorStore<br/>auto-creates serverless index]
    Q -- no --> M[InMemoryVectorStore]
```
