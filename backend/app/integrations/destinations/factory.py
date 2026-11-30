"""Destinations provider factory.

Returns the live countries-dataset provider (keyless, free) when enabled, else the
curated offline provider. A process-wide singleton reuses the provider's HTTP pool
and lets its in-memory cache persist across requests.
"""

from __future__ import annotations

from app.core.config import Settings, get_settings
from app.integrations.destinations.base import DestinationProvider
from app.integrations.destinations.countries import CountriesDestinationProvider
from app.integrations.destinations.offline import OfflineDestinationProvider
from app.integrations.shared.cache import get_provider_cache

_provider: DestinationProvider | None = None


def create_destination_provider(settings: Settings | None = None) -> DestinationProvider:
    """Create (once) the destinations provider (countries dataset → offline)."""
    global _provider
    if _provider is not None:
        return _provider

    settings = settings or get_settings()
    if settings.destinations_enabled:
        _provider = CountriesDestinationProvider(
            dataset_url=settings.countries_dataset_url,
            cache=get_provider_cache(settings),
            cache_ttl=settings.destinations_cache_ttl_seconds,
            user_agent=f"{settings.app_name}/{settings.app_version} ({settings.contact_email})",
            timeout=settings.provider_timeout_seconds,
            max_retries=settings.provider_max_retries,
        )
    else:
        _provider = OfflineDestinationProvider()
    return _provider


def reset_destination_provider() -> None:
    """Clear the cached singleton (tests)."""
    global _provider
    _provider = None
