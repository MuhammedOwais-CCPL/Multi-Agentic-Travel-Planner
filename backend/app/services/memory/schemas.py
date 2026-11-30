"""Memory domain schemas.

Memory is modeled as multiple domains (conversation, preferences, trips, …),
each a ``MemoryType``. A ``MemoryItem`` is the unit stored/retrieved; Pinecone
holds its vector, PostgreSQL (later) the authoritative metadata row.
"""

from pydantic import BaseModel, Field

from app.models.memory import MemoryType
from app.utils.datetime import utcnow

__all__ = ["MemoryHit", "MemoryItem", "MemoryType"]


class MemoryItem(BaseModel):
    """A single memory: content + provenance + metadata."""

    id: str
    user_id: str
    memory_type: MemoryType
    content: str
    conversation_id: str | None = None
    source: str = "system"
    metadata: dict[str, str] = Field(default_factory=dict)
    created_at: str = Field(default_factory=lambda: utcnow().isoformat())


class MemoryHit(BaseModel):
    """A retrieved memory with its similarity score."""

    item: MemoryItem
    score: float
