"""Offline image provider — returns no images (graceful no-op).

Used when image enrichment is disabled or in tests. Places simply render without
a photo rather than showing a fabricated one.
"""

from __future__ import annotations

from app.integrations.images.base import ImageProvider


class OfflineImageProvider(ImageProvider):
    """No-op provider; returns no images."""

    name = "offline"
    is_live = False

    async def images_for(self, names: list[str], *, context: str | None = None) -> dict[str, str]:
        return {}
