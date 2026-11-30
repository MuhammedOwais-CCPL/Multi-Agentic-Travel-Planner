"""Concrete tools wiring agents to the provider layer.

Each tool owns a *primary* provider (live when its key is set, offline otherwise)
and an explicit *offline* provider for fallback. ``run`` translates a normalized
tool input into a provider call and returns the normalized provider result,
degrading to offline on any provider error via ``call_with_fallback``.
"""

from __future__ import annotations

import logging

from app.agents.tools.base import Tool, call_with_fallback
from app.agents.tools.schemas import (
    CurrencyInput,
    FlightSearchInput,
    HotelSearchInput,
    PlaceSearchInput,
    WeatherInput,
)
from app.integrations.currency.base import ConversionResult, CurrencyProvider
from app.integrations.flights.base import FlightProvider, FlightSearch
from app.integrations.hotels.base import HotelProvider, HotelSearch
from app.integrations.images.base import ImageProvider
from app.integrations.places.base import PlaceProvider, PlaceSearch
from app.integrations.shared.booking import (
    flight_booking_url,
    hotel_booking_url,
    place_maps_url,
)
from app.integrations.weather.base import WeatherProvider, WeatherReport

logger = logging.getLogger("app.agents.tools")


class FlightSearchTool(Tool[FlightSearchInput, FlightSearch]):
    name = "flight_search"
    description = "Search normalized flight options for a route and dates."
    input_schema = FlightSearchInput
    output_schema = FlightSearch

    def __init__(self, primary: FlightProvider, offline: FlightProvider) -> None:
        self._primary = primary
        self._offline = offline

    async def run(self, payload: FlightSearchInput) -> FlightSearch:
        result = await call_with_fallback(
            tool=self.name,
            primary=self._primary,
            offline=self._offline,
            op=lambda p: p.search(
                origin=payload.origin,
                destination=payload.destination,
                depart_date=payload.depart_date,
                return_date=payload.return_date,
                adults=payload.adults,
            ),
        )
        # Attach a real Google Flights deep link to each option (route-level).
        url = flight_booking_url(
            origin=payload.origin,
            destination=payload.destination,
            depart_date=payload.depart_date,
            return_date=payload.return_date,
        )
        for option in result.options:
            option.booking_url = url
        return result


class HotelSearchTool(Tool[HotelSearchInput, HotelSearch]):
    name = "hotel_search"
    description = "Search normalized accommodation options."
    input_schema = HotelSearchInput
    output_schema = HotelSearch

    def __init__(
        self,
        primary: HotelProvider,
        offline: HotelProvider,
        *,
        affiliate_id: str | None = None,
    ) -> None:
        self._primary = primary
        self._offline = offline
        self._affiliate_id = affiliate_id

    async def run(self, payload: HotelSearchInput) -> HotelSearch:
        result = await call_with_fallback(
            tool=self.name,
            primary=self._primary,
            offline=self._offline,
            op=lambda p: p.search(
                destination=payload.destination,
                check_in=payload.check_in,
                check_out=payload.check_out,
                adults=payload.adults,
                max_price_per_night=payload.max_price_per_night,
            ),
        )
        # Attach a real Booking.com deep link (per hotel), affiliate-tagged if set.
        for option in result.options:
            option.booking_url = hotel_booking_url(
                name=option.name,
                destination=payload.destination,
                check_in=payload.check_in,
                check_out=payload.check_out,
                adults=payload.adults,
                affiliate_id=self._affiliate_id,
            )
        return result


class PlaceSearchTool(Tool[PlaceSearchInput, PlaceSearch]):
    """Backs both restaurant (category=restaurant) and attraction searches."""

    name = "place_search"
    description = "Search restaurants, attractions, museums, parks, and shopping."
    input_schema = PlaceSearchInput
    output_schema = PlaceSearch

    def __init__(
        self,
        primary: PlaceProvider,
        offline: PlaceProvider,
        *,
        images: ImageProvider | None = None,
    ) -> None:
        self._primary = primary
        self._offline = offline
        self._images = images

    async def run(self, payload: PlaceSearchInput) -> PlaceSearch:
        result = await call_with_fallback(
            tool=self.name,
            primary=self._primary,
            offline=self._offline,
            op=lambda p: p.search(
                destination=payload.destination,
                category=payload.category,
                cuisine=payload.cuisine,
                limit=payload.limit,
            ),
        )
        # Attach a Google Maps link to each place (by coordinates when known).
        for option in result.options:
            option.maps_url = place_maps_url(
                name=option.name,
                address=option.address,
                latitude=option.latitude,
                longitude=option.longitude,
            )
        # Enrich with a representative photo (best-effort; never fails the search).
        if self._images and result.options:
            try:
                photos = await self._images.images_for(
                    [o.name for o in result.options], context=payload.destination
                )
                for option in result.options:
                    option.image_url = photos.get(option.name)
            except Exception as exc:  # noqa: BLE001 - images are decorative, never block results
                logger.warning("place image enrichment failed (non-critical): %s", exc)
        return result


class WeatherTool(Tool[WeatherInput, WeatherReport]):
    name = "weather"
    description = "Get current weather, forecast, and packing advice."
    input_schema = WeatherInput
    output_schema = WeatherReport

    def __init__(self, primary: WeatherProvider, offline: WeatherProvider) -> None:
        self._primary = primary
        self._offline = offline

    async def run(self, payload: WeatherInput) -> WeatherReport:
        return await call_with_fallback(
            tool=self.name,
            primary=self._primary,
            offline=self._offline,
            op=lambda p: p.report(payload.destination, date=payload.date),
        )


class CurrencyTool(Tool[CurrencyInput, ConversionResult]):
    name = "currency"
    description = "Convert an amount between currencies using live FX rates."
    input_schema = CurrencyInput
    output_schema = ConversionResult

    def __init__(self, primary: CurrencyProvider, offline: CurrencyProvider) -> None:
        self._primary = primary
        self._offline = offline

    async def run(self, payload: CurrencyInput) -> ConversionResult:
        return await call_with_fallback(
            tool=self.name,
            primary=self._primary,
            offline=self._offline,
            op=lambda p: p.convert(payload.amount, payload.from_currency, payload.to_currency),
        )
