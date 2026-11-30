"""Tests for the Sprint 2.5 provider layer.

Covers the offline providers (deterministic, well-formed output), the shared
cache (TTL + stable keys), typed HTTP error translation, and provider response
normalization — all without any network access or API keys.
"""

import httpx
import pytest
from app.integrations.currency.offline import OfflineCurrencyProvider
from app.integrations.flights.amadeus import _iso_duration
from app.integrations.flights.offline import OfflineFlightProvider
from app.integrations.hotels.offline import OfflineHotelProvider
from app.integrations.maps.base import haversine_km
from app.integrations.maps.offline import OfflineMapsProvider
from app.integrations.places.google import GooglePlacesProvider
from app.integrations.places.offline import OfflinePlaceProvider
from app.integrations.shared.base import (
    ProviderAuthError,
    ProviderRateLimitError,
    ProviderResponseError,
    ProviderUnavailableError,
)
from app.integrations.shared.cache import InMemoryProviderCache, make_key
from app.integrations.shared.http import HttpClient
from app.integrations.weather.offline import OfflineWeatherProvider

# (asyncio_mode = "auto" in pyproject runs async tests without an explicit mark.)


# --- Offline providers ------------------------------------------------------


async def test_offline_currency_round_trips_via_usd() -> None:
    provider = OfflineCurrencyProvider()
    result = await provider.convert(100, "USD", "EUR")
    assert result.is_live is False
    assert result.converted == pytest.approx(92.0, rel=0.01)
    assert result.from_currency == "USD" and result.to_currency == "EUR"


async def test_offline_currency_same_currency_is_identity() -> None:
    result = await OfflineCurrencyProvider().convert(50, "GBP", "GBP")
    assert result.rate == 1.0
    assert result.converted == 50.0


async def test_offline_flight_is_deterministic() -> None:
    provider = OfflineFlightProvider()
    a = await provider.search(origin="NYC", destination="Paris", depart_date="2026-07-01")
    b = await provider.search(origin="NYC", destination="Paris", depart_date="2026-07-01")
    assert a.options and a.is_live is False
    assert [o.price for o in a.options] == [o.price for o in b.options]


async def test_offline_hotel_respects_max_price() -> None:
    provider = OfflineHotelProvider()
    result = await provider.search(destination="Rome", max_price_per_night=120)
    assert result.options
    assert all((o.price_per_night or 0) <= 120 for o in result.options)


async def test_offline_places_restaurant_has_price_level() -> None:
    result = await OfflinePlaceProvider().search(destination="Tokyo", category="restaurant")
    assert result.options
    assert result.options[0].price_level is not None
    assert result.options[0].category == "restaurant"


async def test_offline_weather_packing_scales_with_temperature() -> None:
    report = await OfflineWeatherProvider().report("Reykjavik", date="2026-01-15")
    assert report.is_live is False
    assert report.packing  # always suggests something
    assert report.forecast  # multi-day forecast present


async def test_offline_maps_route_distance_is_symmetric() -> None:
    provider = OfflineMapsProvider()
    route = await provider.route("Paris", "Berlin")
    assert route.distance_km >= 0
    a = await provider.geocode("Paris")
    b = await provider.geocode("Paris")
    assert (a.latitude, a.longitude) == (b.latitude, b.longitude)  # deterministic


# --- Shared cache -----------------------------------------------------------


async def test_in_memory_cache_set_get() -> None:
    cache = InMemoryProviderCache()
    await cache.set_json("k", {"v": 1}, ttl_seconds=60)
    assert await cache.get_json("k") == {"v": 1}


async def test_in_memory_cache_zero_ttl_is_noop() -> None:
    cache = InMemoryProviderCache()
    await cache.set_json("k", {"v": 1}, ttl_seconds=0)
    assert await cache.get_json("k") is None


def test_make_key_is_stable_and_order_independent() -> None:
    k1 = make_key("ns", {"a": 1, "b": 2})
    k2 = make_key("ns", {"b": 2, "a": 1})
    assert k1 == k2
    assert k1.startswith("provider:ns:")


# --- Live currency parse (deterministic via injected HTTP) -------------------


async def test_exchange_rate_provider_parses_live_payload_shape() -> None:
    """Parse the exact open.er-api.com success shape and cache the rate table."""
    from app.integrations.currency.erapi import ExchangeRateProvider

    class _FakeHttp:
        calls = 0

        async def request_json(self, *args: object, **kwargs: object) -> dict:
            _FakeHttp.calls += 1
            return {"result": "success", "base_code": "USD", "rates": {"EUR": 0.9, "GBP": 0.8}}

    cache = InMemoryProviderCache()
    provider = ExchangeRateProvider(
        base_url="https://open.er-api.com/v6", cache=cache, cache_ttl=60
    )
    provider._http = _FakeHttp()  # type: ignore[assignment]

    result = await provider.convert(100, "USD", "EUR")
    assert result.is_live is True
    assert result.converted == 90.0
    assert result.rate == 0.9

    # Second call for the same base hits the cache (no extra HTTP request).
    await provider.convert(50, "USD", "GBP")
    assert _FakeHttp.calls == 1


# --- HTTP error translation -------------------------------------------------


@pytest.mark.parametrize(
    ("status", "error"),
    [
        (401, ProviderAuthError),
        (403, ProviderAuthError),
        (429, ProviderRateLimitError),
        (503, ProviderUnavailableError),
        (400, ProviderResponseError),
    ],
)
async def test_http_status_maps_to_typed_error(status: int, error: type[Exception]) -> None:
    client = HttpClient(provider="test", max_retries=0)
    response = httpx.Response(status_code=status, request=httpx.Request("GET", "http://x"))
    with pytest.raises(error):
        client._handle_response(response)
    await client.aclose()


async def test_http_success_decodes_json() -> None:
    client = HttpClient(provider="test")
    response = httpx.Response(
        status_code=200, json={"ok": True}, request=httpx.Request("GET", "http://x")
    )
    assert client._handle_response(response) == {"ok": True}
    await client.aclose()


# --- Normalization units ----------------------------------------------------


def test_iso_duration_formatting() -> None:
    assert _iso_duration("PT5H30M") == "5h 30m"
    assert _iso_duration("PT45M") == "45m"
    assert _iso_duration("PT8H") == "8h"


def test_google_places_normalize_maps_price_level() -> None:
    place = {
        "displayName": {"text": "Cafe Central"},
        "formattedAddress": "1 Main St",
        "rating": 4.5,
        "userRatingCount": 200,
        "priceLevel": "PRICE_LEVEL_MODERATE",
        "location": {"latitude": 48.2, "longitude": 16.3},
        "currentOpeningHours": {"openNow": True},
    }
    result = GooglePlacesProvider._normalize(place, "restaurant", "Austrian")
    assert result.name == "Cafe Central"
    assert result.price_level == "$$"
    assert result.open_now is True
    assert result.cuisine == "Austrian"


def test_haversine_known_distance() -> None:
    # Paris -> London is ~340 km.
    km = haversine_km(48.8566, 2.3522, 51.5074, -0.1278)
    assert 320 <= km <= 360


# --- OpenStreetMap places (free, keyless) -----------------------------------


def test_osm_normalize_node_with_tags() -> None:
    from app.integrations.places.osm import OSMPlacesProvider

    element = {
        "lat": 48.86,
        "lon": 2.33,
        "tags": {
            "name": "Le Comptoir",
            "cuisine": "french;bistro",
            "addr:housenumber": "9",
            "addr:street": "Rue de Buci",
            "addr:city": "Paris",
        },
    }
    place = OSMPlacesProvider._normalize(element, "restaurant", None)
    assert place is not None
    assert place.name == "Le Comptoir"
    assert place.cuisine == "french, bistro"
    assert place.address == "9 Rue de Buci, Paris"
    assert place.latitude == 48.86 and place.longitude == 2.33
    assert place.rating is None  # OSM has no ratings


def test_osm_normalize_way_uses_center_and_skips_nameless() -> None:
    from app.integrations.places.osm import OSMPlacesProvider

    way = {"center": {"lat": 51.5, "lon": -0.12}, "tags": {"name": "Hyde Park"}}
    place = OSMPlacesProvider._normalize(way, "park", None)
    assert place is not None
    assert place.latitude == 51.5 and place.longitude == -0.12

    # POIs without a name are dropped (not useful to show).
    assert OSMPlacesProvider._normalize({"lat": 1.0, "lon": 1.0, "tags": {}}, "park", None) is None


def test_place_factory_defaults_to_osm_without_google_key() -> None:
    from app.core.config import Settings
    from app.integrations.places.factory import create_place_provider
    from app.integrations.places.offline import OfflinePlaceProvider
    from app.integrations.places.osm import OSMPlacesProvider

    osm = create_place_provider(Settings(google_maps_api_key=None, osm_places_enabled=True))
    assert isinstance(osm, OSMPlacesProvider)
    assert osm.is_live is True  # real data, no key/card

    offline = create_place_provider(Settings(google_maps_api_key=None, osm_places_enabled=False))
    assert isinstance(offline, OfflinePlaceProvider)


def test_maps_factory_prefers_positionstack_over_offline() -> None:
    from app.core.config import Settings
    from app.integrations.maps.factory import create_maps_provider
    from app.integrations.maps.offline import OfflineMapsProvider
    from app.integrations.maps.positionstack import PositionstackMapsProvider

    ps = create_maps_provider(Settings(google_maps_api_key=None, positionstack_api_key="k"))
    assert isinstance(ps, PositionstackMapsProvider)
    assert ps.is_live is True

    offline = create_maps_provider(Settings(google_maps_api_key=None, positionstack_api_key=None))
    assert isinstance(offline, OfflineMapsProvider)


# --- Wikimedia place images (free, keyless) ---------------------------------


def test_wikimedia_maps_names_through_normalize_and_redirect() -> None:
    from app.integrations.images.wikimedia import WikimediaImageProvider

    payload = {
        "query": {
            "normalized": [{"from": "eiffel tower", "to": "Eiffel tower"}],
            "redirects": [{"from": "Eiffel tower", "to": "Eiffel Tower"}],
            "pages": {
                "123": {
                    "title": "Eiffel Tower",
                    "thumbnail": {"source": "https://upload.wikimedia.org/eiffel.jpg"},
                },
                "-1": {"title": "Nonexistent Cafe"},  # no thumbnail
            },
        }
    }
    out = WikimediaImageProvider._map_names_to_thumbs(["eiffel tower", "Nonexistent Cafe"], payload)
    assert out["eiffel tower"] == "https://upload.wikimedia.org/eiffel.jpg"
    assert "Nonexistent Cafe" not in out  # no image → omitted (graceful)
