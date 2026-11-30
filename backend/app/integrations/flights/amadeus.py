"""Live flight provider backed by Amadeus Self-Service flight-offers search.

Resolves origin/destination names to IATA codes, queries flight offers, and
normalizes the (deeply nested) Amadeus response into :class:`FlightResult`s.
Results are cached to protect the sandbox quota. Requires a departure date and a
resolvable origin; when either is missing it raises so the tool can fall back to
the offline provider.
"""

from __future__ import annotations

import logging
from typing import Any

from app.integrations.flights.base import FlightProvider, FlightResult, FlightSearch
from app.integrations.shared.amadeus import AmadeusClient
from app.integrations.shared.base import ProviderResponseError
from app.integrations.shared.cache import ProviderCache, make_key

logger = logging.getLogger("app.providers.flights")


class AmadeusFlightProvider(FlightProvider):
    """Amadeus flight-offers provider."""

    name = "amadeus"
    is_live = True

    def __init__(self, *, client: AmadeusClient, cache: ProviderCache, cache_ttl: int) -> None:
        self._client = client
        self._cache = cache
        self._cache_ttl = cache_ttl

    async def search(
        self,
        *,
        origin: str | None,
        destination: str,
        depart_date: str | None = None,
        return_date: str | None = None,
        adults: int = 1,
    ) -> FlightSearch:
        if not depart_date:
            raise ProviderResponseError(
                "amadeus flight search requires a departure date", provider=self.name
            )
        if not origin:
            raise ProviderResponseError(
                "amadeus flight search requires an origin city", provider=self.name
            )

        key = make_key(
            "flights.search",
            {
                "o": origin.lower(),
                "d": destination.lower(),
                "dep": depart_date,
                "ret": return_date,
                "ad": adults,
            },
        )
        cached = await self._cache.get_json(key)
        if cached is not None:
            return FlightSearch.model_validate(cached)

        origin_code = await self._client.city_code(origin)
        dest_code = await self._client.city_code(destination)
        if not origin_code or not dest_code:
            raise ProviderResponseError(
                f"could not resolve airport codes for {origin}/{destination}", provider=self.name
            )

        params: dict[str, Any] = {
            "originLocationCode": origin_code,
            "destinationLocationCode": dest_code,
            "departureDate": depart_date,
            "adults": max(1, adults),
            "max": 6,
            "currencyCode": "USD",
        }
        if return_date:
            params["returnDate"] = return_date

        payload = await self._client.get("/v2/shopping/flight-offers", params)
        carriers = (payload.get("dictionaries") or {}).get("carriers", {})
        options = [self._normalize(offer, carriers) for offer in payload.get("data", [])[:6]]

        result = FlightSearch(options=options, source=self.name, is_live=True)
        await self._cache.set_json(key, result.model_dump(), self._cache_ttl)
        return result

    @staticmethod
    def _normalize(offer: dict[str, Any], carriers: dict[str, str]) -> FlightResult:
        itineraries = offer.get("itineraries") or [{}]
        first = itineraries[0]
        segments = first.get("segments") or [{}]
        dep = segments[0].get("departure", {})
        arr = segments[-1].get("arrival", {})
        carrier_code = segments[0].get("carrierCode", "")
        price = offer.get("price", {})
        return FlightResult(
            airline=carriers.get(carrier_code, carrier_code or "Unknown"),
            flight_number=f"{carrier_code}{segments[0].get('number', '')}" or None,
            origin=dep.get("iataCode", ""),
            destination=arr.get("iataCode", ""),
            departure_time=dep.get("at"),
            arrival_time=arr.get("at"),
            duration=_iso_duration(first.get("duration", "")),
            stops=max(0, len(segments) - 1),
            price=float(price.get("total", 0.0) or 0.0),
            currency=price.get("currency", "USD"),
        )


def _iso_duration(value: str) -> str:
    """Convert an ISO-8601 duration like ``PT5H30M`` to ``5h 30m``."""
    if not value.startswith("PT"):
        return value
    body = value[2:]
    hours = minutes = ""
    if "H" in body:
        hours, body = body.split("H", 1)
        hours = f"{hours}h"
    if "M" in body:
        minutes = f"{body.split('M', 1)[0]}m"
    return " ".join(p for p in (hours, minutes) if p) or value
