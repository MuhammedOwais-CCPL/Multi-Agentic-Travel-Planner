"""Live currency provider backed by open.er-api.com (no API key required).

Endpoint: ``GET {base}/latest/{BASE_CURRENCY}`` returns::

    {"result": "success", "base_code": "USD", "rates": {"EUR": 0.92, ...}}

We fetch rates for the source currency once (cached) and read the destination
rate from the table. On any provider error the caller falls back to the offline
provider, so a network blip degrades to estimated rates rather than failing.
"""

from __future__ import annotations

import logging

from app.integrations.currency.base import ConversionResult, CurrencyProvider
from app.integrations.shared.base import ProviderResponseError
from app.integrations.shared.cache import ProviderCache, make_key
from app.integrations.shared.http import HttpClient

logger = logging.getLogger("app.providers.currency")


class ExchangeRateProvider(CurrencyProvider):
    """open.er-api.com FX provider."""

    name = "open.er-api.com"
    is_live = True

    def __init__(
        self,
        *,
        base_url: str,
        cache: ProviderCache,
        cache_ttl: int,
        timeout: float = 12.0,
        max_retries: int = 2,
        api_key: str | None = None,
    ) -> None:
        self._base_url = base_url.rstrip("/")
        self._cache = cache
        self._cache_ttl = cache_ttl
        self._api_key = api_key
        self._http = HttpClient(provider=self.name, timeout=timeout, max_retries=max_retries)

    async def convert(
        self, amount: float, from_currency: str, to_currency: str
    ) -> ConversionResult:
        src = from_currency.upper()
        dst = to_currency.upper()
        rates = await self._rates_for(src)

        if dst not in rates:
            raise ProviderResponseError(
                f"currency {dst} not available from {self.name}", provider=self.name
            )
        rate = float(rates[dst])
        return ConversionResult(
            amount=amount,
            converted=round(amount * rate, 2),
            rate=round(rate, 6),
            from_currency=src,
            to_currency=dst,
            source=self.name,
            is_live=True,
        )

    async def _rates_for(self, base: str) -> dict[str, float]:
        """Return the rate table for ``base``, using the cache when possible."""
        key = make_key("currency.rates", {"base": base, "url": self._base_url})
        cached = await self._cache.get_json(key)
        if cached is not None:
            rates_cached: dict[str, float] = cached.get("rates", {})
            return rates_cached

        # open.er-api.com keyless path: /v6/latest/{BASE}. A keyed plan would use
        # /v6/{key}/latest/{BASE}; we honour that shape when a key is configured.
        if self._api_key:
            path = f"/{self._api_key}/latest/{base}"
        else:
            path = f"/latest/{base}"

        payload = await self._http.request_json("GET", f"{self._base_url}{path}")
        if payload.get("result") != "success" or "rates" not in payload:
            raise ProviderResponseError(
                f"{self.name} returned an unsuccessful FX payload", provider=self.name
            )
        rates: dict[str, float] = payload["rates"]
        await self._cache.set_json(key, {"rates": rates}, self._cache_ttl)
        return rates
