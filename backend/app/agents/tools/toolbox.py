"""ToolBox — the set of provider-backed tools handed to an agent run.

Built once per run (cheap; providers are lightweight and share process-wide
caches/clients) and carried on the :class:`ExecutionContext`. Agents call
``context.tools.flight`` etc. and never touch providers or SDKs directly. Tests
construct a ToolBox with fake providers to exercise agents offline.
"""

from __future__ import annotations

from dataclasses import dataclass

from app.agents.tools.catalog import (
    CurrencyTool,
    FlightSearchTool,
    HotelSearchTool,
    PlaceSearchTool,
    WeatherTool,
)
from app.core.config import Settings, get_settings
from app.integrations.currency.factory import create_currency_provider
from app.integrations.currency.offline import OfflineCurrencyProvider
from app.integrations.flights.factory import create_flight_provider
from app.integrations.flights.offline import OfflineFlightProvider
from app.integrations.hotels.factory import create_hotel_provider
from app.integrations.hotels.offline import OfflineHotelProvider
from app.integrations.images.factory import create_image_provider
from app.integrations.places.factory import create_place_provider
from app.integrations.places.offline import OfflinePlaceProvider
from app.integrations.weather.factory import create_weather_provider
from app.integrations.weather.offline import OfflineWeatherProvider


@dataclass(frozen=True)
class ToolBox:
    """Typed bundle of the tools available to agents during a run."""

    flight: FlightSearchTool
    hotel: HotelSearchTool
    place: PlaceSearchTool
    weather: WeatherTool
    currency: CurrencyTool

    def describe(self) -> list[dict[str, object]]:
        """Machine-readable specs for all tools (for the /agents endpoint/docs)."""
        return [
            t.describe() for t in (self.flight, self.hotel, self.place, self.weather, self.currency)
        ]


def create_toolbox(settings: Settings | None = None) -> ToolBox:
    """Construct the full tool set, choosing live vs offline providers from env."""
    settings = settings or get_settings()
    return ToolBox(
        flight=FlightSearchTool(create_flight_provider(settings), OfflineFlightProvider()),
        hotel=HotelSearchTool(
            create_hotel_provider(settings),
            OfflineHotelProvider(),
            affiliate_id=settings.booking_affiliate_id,
        ),
        place=PlaceSearchTool(
            create_place_provider(settings),
            OfflinePlaceProvider(),
            images=create_image_provider(settings),
        ),
        weather=WeatherTool(create_weather_provider(settings), OfflineWeatherProvider()),
        currency=CurrencyTool(create_currency_provider(settings), OfflineCurrencyProvider()),
    )
