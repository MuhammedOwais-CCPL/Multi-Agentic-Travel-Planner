"""Memory service package.

Orchestrates long-term memory: embeddings (EmbeddingService) + vector storage
(VectorStore) + PostgreSQL metadata (MemoryService), with per-user namespace
isolation. ``MemoryManager`` is the vector orchestrator; ``MemoryService`` adds
the authoritative DB rows; ``MemoryRetriever`` builds personalization context.
"""

from app.services.memory.embeddings import EmbeddingService
from app.services.memory.manager import MemoryManager
from app.services.memory.retriever import MemoryRetriever
from app.services.memory.schemas import MemoryHit, MemoryItem, MemoryType
from app.services.memory.service import MemoryService
from app.services.memory.summarizer import ConversationSummarizer

__all__ = [
    "ConversationSummarizer",
    "EmbeddingService",
    "MemoryHit",
    "MemoryItem",
    "MemoryManager",
    "MemoryRetriever",
    "MemoryService",
    "MemoryType",
]
