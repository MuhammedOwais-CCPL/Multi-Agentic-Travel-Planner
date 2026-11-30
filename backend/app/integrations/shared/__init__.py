"""Shared building blocks for travel-provider integrations (Sprint 2.5).

Every external travel service (flights, hotels, places, weather, currency, maps)
is reached through the same layered contract::

    Agent -> Tool -> Provider -> External API

The pieces here are provider-agnostic: a common ``Provider`` base + a typed
error hierarchy (``base``), a resilient async HTTP client (``http``), and a
response cache that uses Redis when configured and an in-process store otherwise
(``cache``). Concrete providers depend only on these abstractions, so swapping
a vendor never touches agent or tool code.
"""

from app.integrations.shared.base import (
    Provider,
    ProviderAuthError,
    ProviderError,
    ProviderRateLimitError,
    ProviderResponseError,
    ProviderTimeoutError,
    ProviderUnavailableError,
)
from app.integrations.shared.cache import ProviderCache, get_provider_cache
from app.integrations.shared.http import HttpClient

__all__ = [
    "HttpClient",
    "Provider",
    "ProviderAuthError",
    "ProviderCache",
    "ProviderError",
    "ProviderRateLimitError",
    "ProviderResponseError",
    "ProviderTimeoutError",
    "ProviderUnavailableError",
    "get_provider_cache",
]
