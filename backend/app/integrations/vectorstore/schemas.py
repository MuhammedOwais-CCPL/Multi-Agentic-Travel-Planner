"""Vector store value objects (provider-agnostic)."""

from dataclasses import dataclass, field
from typing import Any


@dataclass
class VectorRecord:
    """A vector plus its id and metadata, to upsert into a namespace."""

    id: str
    values: list[float]
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class VectorMatch:
    """A query hit: id, similarity score, and metadata."""

    id: str
    score: float
    metadata: dict[str, Any] = field(default_factory=dict)
