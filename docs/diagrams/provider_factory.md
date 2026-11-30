# Provider Factory

**Sprint:** 2.3 (Gemini Integration) · **Last updated:** 2026-06-30

Factories select the active backend from settings, with a safe offline fallback —
the same pattern across LLM, embeddings, and (Sprint 2.4) the vector store.

```mermaid
flowchart TD
    S[Settings] --> LF{gemini_api_key set?}
    LF -- yes --> G[GeminiProvider]
    LF -- no --> E[EchoProvider]
    G --> LS[LLMService]
    E --> LS

    S --> EF{gemini_api_key set?}
    EF -- yes --> GE[GeminiEmbeddingProvider]
    EF -- no --> HE[HashingEmbeddingProvider]
    GE --> ES[EmbeddingService]
    HE --> ES

    S --> VF{pinecone_api_key set?}
    VF -- yes --> PV[PineconeVectorStore]
    VF -- no --> MV[InMemoryVectorStore]
```

## Principle
Every external dependency lives behind an interface chosen by a factory from
env config, always with a no-key fallback so the app builds, runs, and tests
offline — then upgrades to the real provider the moment a key is added. No code
changes at call sites.
