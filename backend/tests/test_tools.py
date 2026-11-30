"""Tests for the tool layer: live→offline fallback, pass-through, booking links."""

from app.agents.tools.catalog import (
    CurrencyTool,
    FlightSearchTool,
    HotelSearchTool,
    PlaceSearchTool,
)
from app.agents.tools.schemas import (
    CurrencyInput,
    FlightSearchInput,
    HotelSearchInput,
    PlaceSearchInput,
)
from app.integrations.currency.base import ConversionResult, CurrencyProvider
from app.integrations.currency.offline import OfflineCurrencyProvider
from app.integrations.flights.base import FlightProvider, FlightResult, FlightSearch
from app.integrations.flights.offline import OfflineFlightProvider
from app.integrations.hotels.offline import OfflineHotelProvider
from app.integrations.places.offline import OfflinePlaceProvider
from app.integrations.shared.base import ProviderUnavailableError
from app.integrations.shared.booking import (
    flight_booking_url,
    hotel_booking_url,
    place_maps_url,
)

# (asyncio_mode = "auto" in pyproject runs async tests without an explicit mark.)


class _BoomFlightProvider(FlightProvider):
    name = "boom"
    is_live = True

    async def search(self, **kwargs: object) -> FlightSearch:
        raise ProviderUnavailableError("down", provider="boom")


class _OkFlightProvider(FlightProvider):
    name = "ok"
    is_live = True

    async def search(self, **kwargs: object) -> FlightSearch:
        return FlightSearch(
            options=[FlightResult(airline="OK Air", origin="A", destination="B", price=100)],
            source="ok",
            is_live=True,
        )


class _BoomCurrencyProvider(CurrencyProvider):
    name = "boom"
    is_live = True

    async def convert(
        self, amount: float, from_currency: str, to_currency: str
    ) -> ConversionResult:
        raise ProviderUnavailableError("down", provider="boom")


async def test_flight_tool_falls_back_to_offline_on_provider_error() -> None:
    tool = FlightSearchTool(_BoomFlightProvider(), OfflineFlightProvider())
    result = await tool.run(FlightSearchInput(destination="Paris", depart_date="2026-07-01"))
    # Primary failed → offline result returned, clearly marked non-live.
    assert result.is_live is False
    assert result.options  # offline still produced options


async def test_flight_tool_passes_through_live_result() -> None:
    tool = FlightSearchTool(_OkFlightProvider(), OfflineFlightProvider())
    result = await tool.run(FlightSearchInput(destination="Paris"))
    assert result.is_live is True
    assert result.options[0].airline == "OK Air"


async def test_currency_tool_falls_back_to_offline() -> None:
    tool = CurrencyTool(_BoomCurrencyProvider(), OfflineCurrencyProvider())
    result = await tool.run(CurrencyInput(amount=100, from_currency="USD", to_currency="EUR"))
    assert result.is_live is False
    assert result.converted > 0


# --- Booking deep links ---------------------------------------------------


def test_booking_url_builders_are_pure_and_prefilled() -> None:
    flight = flight_booking_url(origin="NYC", destination="Paris", depart_date="2026-07-01")
    assert flight.startswith("https://www.google.com/travel/flights?q=")
    assert "Paris" in flight and "NYC" in flight

    hotel = hotel_booking_url(name="Hotel X", destination="Paris", check_in="2026-07-01")
    assert hotel.startswith("https://www.booking.com/searchresults.html?")
    assert "checkin=2026-07-01" in hotel
    # Affiliate id is only present when configured.
    assert "aid=" not in hotel
    assert "aid=partner123" in hotel_booking_url(
        name="Hotel X", destination="Paris", affiliate_id="partner123"
    )

    by_coords = place_maps_url(name="Louvre", latitude=48.86, longitude=2.33)
    assert "query=48.86%2C2.33" in by_coords
    by_name = place_maps_url(name="Louvre", address="Rue de Rivoli")
    assert "Louvre" in by_name


async def test_flight_tool_attaches_route_booking_link() -> None:
    tool = FlightSearchTool(OfflineFlightProvider(), OfflineFlightProvider())
    result = await tool.run(
        FlightSearchInput(origin="NYC", destination="Paris", depart_date="2026-07-01")
    )
    assert result.options
    for option in result.options:
        assert option.booking_url and option.booking_url.startswith(
            "https://www.google.com/travel/flights"
        )


async def test_hotel_tool_attaches_affiliate_booking_link() -> None:
    tool = HotelSearchTool(
        OfflineHotelProvider(), OfflineHotelProvider(), affiliate_id="partner123"
    )
    result = await tool.run(HotelSearchInput(destination="Paris", check_in="2026-07-01"))
    assert result.options
    for option in result.options:
        assert option.booking_url and "booking.com" in option.booking_url
        assert "aid=partner123" in option.booking_url


async def test_place_tool_attaches_maps_link() -> None:
    tool = PlaceSearchTool(OfflinePlaceProvider(), OfflinePlaceProvider())
    result = await tool.run(PlaceSearchInput(destination="Paris", category="restaurant"))
    assert result.options
    for option in result.options:
        assert option.maps_url and "google.com/maps" in option.maps_url
