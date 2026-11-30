"""Place-image integration (Wikimedia thumbnails, free/no-card)."""

from app.integrations.images.base import ImageProvider
from app.integrations.images.factory import create_image_provider

__all__ = ["ImageProvider", "create_image_provider"]
