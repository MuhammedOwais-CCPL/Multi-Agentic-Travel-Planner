"""Destination catalogue tests (provider mapping + service filtering)."""

from typing import cast

import pytest
from app.integrations.destinations.base import DestinationProvider, DestinationSearch
from app.integrations.destinations.countries import _category, _record
from app.integrations.destinations.offline import OfflineDestinationProvider
from app.services.destination import DestinationService


def test_record_maps_capital_region_and_flag() -> None:
    country = {
        "name": {"common": "France"},
        "capital": ["Paris"],
        "region": "Europe",
        "subregion": "Western Europe",
        "latlng": [46, 2],
        "cca2": "FR",
    }
    rec = _record(country)
    assert rec is not None
    assert rec.city == "Paris"
    assert rec.country == "France"
    assert rec.slug == "paris"
    assert rec.country_code == "FR"
    assert rec.flag_url == "https://flagcdn.com/w320/fr.png"
    assert rec.latitude == 46 and rec.longitude == 2


def test_record_skips_countries_without_a_capital() -> None:
    assert _record({"name": {"common": "Nowhere"}, "capital": []}) is None


def test_category_heuristics_and_overrides() -> None:
    assert _category("Nassau", "Americas", "Caribbean") == "Beach"
    assert _category("Kathmandu", "Asia", "Southern Asia") == "Mountain"  # override
    assert _category("Berlin", "Europe", "Western Europe") == "City"
    assert _category("Tokyo", "Asia", "Eastern Asia") == "Cultural"


async def test_service_lists_offline_catalogue() -> None:
    svc = DestinationService(OfflineDestinationProvider())
    all_dest = await svc.list_destinations()
    assert len(all_dest) >= 15
    assert all(d.flag_url for d in all_dest)


async def test_service_filters_by_query_region_and_category() -> None:
    svc = DestinationService(OfflineDestinationProvider())
    assert [d.city for d in await svc.list_destinations(query="paris")] == ["Paris"]
    europe = await svc.list_destinations(region="Europe")
    assert europe and all(d.region == "Europe" for d in europe)
    beaches = await svc.list_destinations(category="Beach")
    assert beaches and all(d.category == "Beach" for d in beaches)
    assert await svc.list_destinations(limit=3) and len(await svc.list_destinations(limit=3)) == 3


async def test_service_falls_back_to_offline_on_provider_error() -> None:
    class BoomProvider(DestinationProvider):
        name = "boom"
        is_live = True

        async def list_destinations(self) -> DestinationSearch:
            raise RuntimeError("network down")

    svc = DestinationService(cast(DestinationProvider, BoomProvider()))
    dest = await svc.list_destinations()
    assert len(dest) >= 15  # curated offline set kept Explore alive


@pytest.mark.parametrize("bad", ["  ", "1"])
def test_slugify_never_empty(bad: str) -> None:
    from app.integrations.destinations.countries import _slugify

    assert _slugify(bad)
