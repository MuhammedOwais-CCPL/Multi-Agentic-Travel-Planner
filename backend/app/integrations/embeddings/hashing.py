"""Deterministic hashing embedding provider (offline fallback / tests).

Produces stable, normalized bag-of-words hashed vectors so the memory layer can
store and semantically-ish retrieve without any network or API key. Not as good
as a real model, but deterministic and dependency-free — ideal for tests and
no-key local dev.
"""

import hashlib
import math
import re

from app.integrations.embeddings.base import EmbeddingProvider

_TOKEN = re.compile(r"[a-z0-9]+")


class HashingEmbeddingProvider(EmbeddingProvider):
    name = "hashing"
    model = "hashing"

    def __init__(self, *, dimension: int = 768) -> None:
        self.dimension = dimension

    def _vector(self, text: str) -> list[float]:
        vec = [0.0] * self.dimension
        for token in _TOKEN.findall(text.lower()):
            digest = hashlib.md5(token.encode()).hexdigest()  # noqa: S324 - non-crypto use
            idx = int(digest, 16) % self.dimension
            vec[idx] += 1.0
        norm = math.sqrt(sum(v * v for v in vec))
        if norm > 0:
            vec = [v / norm for v in vec]
        return vec

    async def embed(self, texts: list[str], *, query: bool = False) -> list[list[float]]:
        return [self._vector(t) for t in texts]
