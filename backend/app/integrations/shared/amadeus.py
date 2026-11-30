"""Shared Amadeus Self-Service client (OAuth2 + transport).

Amadeus powers two of our domains (flights + hotels), so the auth/token handling
and city-code resolution live here once and are reused by both providers. This is
vendor *transport* — not domain logic — which is why it sits in ``shared``.

Auth: OAuth2 client-credentials. We fetch a bearer token, cache it in-process
until shortly before expiry, and attach it to every request. City/airport names
are resolved to IATA codes via the reference-data endpoint (cached).
"""

from __future__ import annotations

import logging
import time
from typing import Any

from app.core.config import Settings, get_settings
from app.integrations.shared.base import ProviderResponseError
from app.integrations.shared.cache import ProviderCache, get_provider_cache, make_key
from app.integrations.shared.http import HttpClient

logger = logging.getLogger("app.providers.amadeus")


class AmadeusClient:
    """Authenticated Amadeus transport shared across flight + hotel providers."""

    def __init__(
        self,
        *,
        api_key: str,
        api_secret: str,
        base_url: str,
        cache: ProviderCache,
        cache_ttl: int,
        timeout: float = 12.0,
        max_retries: int = 2,
    ) -> None:
        self._api_key = api_key
        self._api_secret = api_secret
        self._cache = cache
        self._cache_ttl = cache_ttl
        self._http = HttpClient(
            provider="amadeus", base_url=base_url, timeout=timeout, max_retries=max_retries
        )
        self._token: str | None = None
        self._token_expiry: float = 0.0

    async def _token_value(self) -> str:
        """Return a valid bearer token, refreshing shortly before expiry."""
        if self._token and time.monotonic() < self._token_expiry:
            return self._token

        payload = await self._http.request_json(
            "POST",
            "/v1/security/oauth2/token",
            data={
                "grant_type": "client_credentials",
                "client_id": self._api_key,
                "client_secret": self._api_secret,
            },
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
        token = payload.get("access_token")
        if not token:
            raise ProviderResponseError("amadeus did not return a token", provider="amadeus")
        # Refresh 60s before the stated expiry to avoid edge-of-expiry failures.
        expires_in = float(payload.get("expires_in", 1799))
        self._token = str(token)
        self._token_expiry = time.monotonic() + max(30.0, expires_in - 60.0)
        return self._token

    async def get(self, path: str, params: dict[str, Any]) -> dict[str, Any]:
        """Authenticated GET returning the decoded JSON body."""
        token = await self._token_value()
        return await self._http.request_json(
            "GET", path, params=params, headers={"Authorization": f"Bearer {token}"}
        )

    async def city_code(self, name: str) -> str | None:
        """Resolve a city/airport name to its IATA code (cached)."""
        key = make_key("amadeus.citycode", {"name": name.lower()})
        cached = await self._cache.get_json(key)
        if cached is not None:
            return cached.get("code")

        payload = await self.get(
            "/v1/reference-data/locations",
            {"keyword": name, "subType": "CITY,AIRPORT", "page[limit]": 1},
        )
        rows = payload.get("data") or []
        code = rows[0].get("iataCode") if rows else None
        await self._cache.set_json(key, {"code": code}, self._cache_ttl)
        return code


# Process-wide singleton: flights + hotels share one client (one token cache).
_amadeus_client: AmadeusClient | None = None


def create_amadeus_client(settings: Settings | None = None) -> AmadeusClient | None:
    """Return the shared Amadeus client, or ``None`` when unconfigured."""
    global _amadeus_client
    settings = settings or get_settings()
    if not settings.amadeus_enabled:
        return None
    if _amadeus_client is None:
        assert settings.amadeus_api_key and settings.amadeus_api_secret  # narrowed by enabled
        _amadeus_client = AmadeusClient(
            api_key=settings.amadeus_api_key,
            api_secret=settings.amadeus_api_secret,
            base_url=settings.amadeus_base_url,
            cache=get_provider_cache(settings),
            cache_ttl=settings.provider_cache_ttl_seconds,
            timeout=settings.provider_timeout_seconds,
            max_retries=settings.provider_max_retries,
        )
    return _amadeus_client
