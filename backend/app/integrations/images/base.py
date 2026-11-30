"""Image provider interface — fetch a representative photo for a place name.

Used to enrich recommended places (attractions, restaurants) with a real
picture. Returns a mapping of ``name -> image_url`` containing only the names a
photo was found for; callers leave the rest without an image (graceful).
"""

from __future__ import annotations

from abc import ABC, abstractmethod


class ImageProvider(ABC):
    """Resolve place names to representative image URLs."""

    name: str = "images"
    is_live: bool = False

    @abstractmethod
    async def images_for(self, names: list[str], *, context: str | None = None) -> dict[str, str]:
        """Return ``{name: image_url}`` for names a photo was found for."""
