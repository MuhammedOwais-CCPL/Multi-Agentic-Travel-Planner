"""Image provider factory — Wikimedia thumbnails (free) unless disabled."""

from __future__ import annotations

from app.core.config import Settings, get_settings
from app.integrations.images.base import ImageProvider
from app.integrations.images.offline import OfflineImageProvider
from app.integrations.images.wikimedia import WikimediaImageProvider
from app.integrations.shared.cache import get_provider_cache


def create_image_provider(settings: Settings | None = None) -> ImageProvider:
    """Return the live Wikimedia image provider, or a no-op when disabled."""
    settings = settings or get_settings()
    if settings.images_enabled:
        return WikimediaImageProvider(
            api_url=settings.wikimedia_api_url,
            cache=get_provider_cache(settings),
            cache_ttl=settings.provider_cache_ttl_seconds,
            user_agent=f"{settings.app_name}/{settings.app_version} ({settings.contact_email})",
            timeout=settings.provider_timeout_seconds,
            max_retries=settings.provider_max_retries,
        )
    return OfflineImageProvider()
