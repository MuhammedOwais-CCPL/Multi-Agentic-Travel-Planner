"""Live hotel provider backed by Amadeus Self-Service hotel search.

Flow: resolve the destination to a city code → list hotels in the city → query
offers for a bounded set of hotel IDs → normalize into :class:`HotelResult`.
Per-night price is derived from the offer total divided by the number of nights.
"""

from __future__ import annotations

import logging
from datetime import date
from typing import Any

from app.integrations.hotels.base import HotelProvider, HotelResult, HotelSearch
from app.integrations.shared.amadeus import AmadeusClient
from app.integrations.shared.base import ProviderResponseError
from app.integrations.shared.cache import ProviderCache, make_key

logger = logging.getLogger("app.providers.hotels")

# Amadeus hotel-offers accepts a bounded list of hotel IDs per call.
_MAX_HOTELS = 12


class AmadeusHotelProvider(HotelProvider):
    """Amadeus hotel-search provider."""

    name = "amadeus"
    is_live = True

    def __init__(self, *, client: AmadeusClient, cache: ProviderCache, cache_ttl: int) -> None:
        self._client = client
        self._cache = cache
        self._cache_ttl = cache_ttl

    async def search(
        self,
        *,
        destination: str,
        check_in: str | None = None,
        check_out: str | None = None,
        adults: int = 1,
        max_price_per_night: float | None = None,
    ) -> HotelSearch:
        key = make_key(
            "hotels.search",
            {"d": destination.lower(), "ci": check_in, "co": check_out, "ad": adults},
        )
        cached = await self._cache.get_json(key)
        if cached is not None:
            return HotelSearch.model_validate(cached)

        city_code = await self._client.city_code(destination)
        if not city_code:
            raise ProviderResponseError(
                f"could not resolve a city code for {destination}", provider=self.name
            )

        listing = await self._client.get(
            "/v1/reference-data/locations/hotels/by-city", {"cityCode": city_code}
        )
        hotel_ids = [row["hotelId"] for row in listing.get("data", []) if row.get("hotelId")][
            :_MAX_HOTELS
        ]
        if not hotel_ids:
            return HotelSearch(options=[], source=self.name, is_live=True, note="No hotels found.")

        params: dict[str, Any] = {"hotelIds": ",".join(hotel_ids), "adults": max(1, adults)}
        if check_in:
            params["checkInDate"] = check_in
        if check_out:
            params["checkOutDate"] = check_out

        offers = await self._client.get("/v3/shopping/hotel-offers", params)
        nights = _nights(check_in, check_out)
        options: list[HotelResult] = []
        for entry in offers.get("data", []):
            hotel = entry.get("hotel", {})
            offer_list = entry.get("offers") or [{}]
            price = offer_list[0].get("price", {})
            total = float(price.get("total", 0.0) or 0.0)
            per_night = round(total / nights, 2) if total else None
            if max_price_per_night and per_night and per_night > max_price_per_night:
                continue
            options.append(
                HotelResult(
                    name=hotel.get("name", "Hotel"),
                    area=hotel.get("cityCode") or destination,
                    rating=_as_float(hotel.get("rating")),
                    price_per_night=per_night,
                    currency=price.get("currency", "USD"),
                    amenities=hotel.get("amenities", []) or [],
                )
            )

        result = HotelSearch(options=options, source=self.name, is_live=True)
        await self._cache.set_json(key, result.model_dump(), self._cache_ttl)
        return result


def _nights(check_in: str | None, check_out: str | None) -> int:
    """Number of nights between two ISO dates (defaults to 1)."""
    try:
        if check_in and check_out:
            delta = (date.fromisoformat(check_out) - date.fromisoformat(check_in)).days
            return max(1, delta)
    except ValueError:
        pass
    return 1


def _as_float(value: Any) -> float | None:
    try:
        return float(value)
    except (TypeError, ValueError):
        return None
