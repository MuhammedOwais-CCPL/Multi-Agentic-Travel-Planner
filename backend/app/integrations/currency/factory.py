"""Currency provider factory.

Returns the live open.er-api.com provider (no key needed) by default, or the
offline static-table provider when explicitly disabled. The *fallback* from live
to offline on a runtime error is handled one layer up, in the tool, so the
factory simply chooses the primary provider.
"""

from __future__ import annotations

from app.core.config import Settings, get_settings
from app.integrations.currency.base import CurrencyProvider
from app.integrations.currency.erapi import ExchangeRateProvider
from app.integrations.currency.offline import OfflineCurrencyProvider
from app.integrations.shared.cache import get_provider_cache


def create_currency_provider(settings: Settings | None = None) -> CurrencyProvider:
    """Create the primary currency provider (live by default — keyless)."""
    settings = settings or get_settings()
    if not settings.exchange_rate_base_url:
        return OfflineCurrencyProvider()
    return ExchangeRateProvider(
        base_url=settings.exchange_rate_base_url,
        cache=get_provider_cache(settings),
        cache_ttl=settings.provider_cache_ttl_seconds,
        timeout=settings.provider_timeout_seconds,
        max_retries=settings.provider_max_retries,
        api_key=settings.exchange_rate_api_key,
    )
