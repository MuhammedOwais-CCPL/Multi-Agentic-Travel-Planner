"""Deterministic offline destinations fallback.

Used when the live dataset can't be fetched (offline/dev/CI) so the Explore page
still shows a real, sensible catalogue. A small curated set of well-known
capitals — no network, no key.
"""

from __future__ import annotations

from app.integrations.destinations.base import (
    DestinationProvider,
    DestinationRecord,
    DestinationSearch,
)

# (city, country, cca2, region, subregion, category)
_CURATED: list[tuple[str, str, str, str, str, str]] = [
    ("Paris", "France", "FR", "Europe", "Western Europe", "City"),
    ("Rome", "Italy", "IT", "Europe", "Southern Europe", "Cultural"),
    ("Tokyo", "Japan", "JP", "Asia", "Eastern Asia", "City"),
    ("Bangkok", "Thailand", "TH", "Asia", "South-Eastern Asia", "Cultural"),
    ("Cairo", "Egypt", "EG", "Africa", "Northern Africa", "Adventure"),
    ("Nairobi", "Kenya", "KE", "Africa", "Eastern Africa", "Adventure"),
    ("Reykjavik", "Iceland", "IS", "Europe", "Northern Europe", "Adventure"),
    ("Athens", "Greece", "GR", "Europe", "Southern Europe", "Cultural"),
    ("Bern", "Switzerland", "CH", "Europe", "Western Europe", "Mountain"),
    ("Kathmandu", "Nepal", "NP", "Asia", "Southern Asia", "Mountain"),
    ("Lisbon", "Portugal", "PT", "Europe", "Southern Europe", "City"),
    ("Male", "Maldives", "MV", "Asia", "Southern Asia", "Beach"),
    ("Washington, D.C.", "United States", "US", "Americas", "North America", "City"),
    ("Ottawa", "Canada", "CA", "Americas", "North America", "City"),
    ("Canberra", "Australia", "AU", "Oceania", "Australia and New Zealand", "Beach"),
    ("Rabat", "Morocco", "MA", "Africa", "Northern Africa", "Adventure"),
    ("Brasília", "Brazil", "BR", "Americas", "South America", "City"),
    ("Mexico City", "Mexico", "MX", "Americas", "North America", "Cultural"),
]


def _slug(city: str) -> str:
    return "".join(c if c.isalnum() else "-" for c in city.lower()).strip("-")


class OfflineDestinationProvider(DestinationProvider):
    """Curated, keyless capital-city catalogue for offline/fallback use."""

    name = "offline"
    is_live = False

    async def list_destinations(self) -> DestinationSearch:
        records = [
            DestinationRecord(
                slug=_slug(city),
                city=city,
                country=country,
                country_code=cca2,
                region=region,
                subregion=subregion,
                category=category,
                tagline=f"Capital of {country} · {subregion}",
                flag_url=f"https://flagcdn.com/w320/{cca2.lower()}.png",
            )
            for (city, country, cca2, region, subregion, category) in _CURATED
        ]
        return DestinationSearch(options=records, source=self.name, is_live=False)
