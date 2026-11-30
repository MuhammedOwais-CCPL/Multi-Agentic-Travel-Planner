"""Deterministic offline flight provider (no network, no key).

Generates a small, stable set of plausible options derived from the route so the
planner stays useful without Amadeus credentials. Clearly labelled non-live.
"""

from __future__ import annotations

from app.integrations.flights.base import FlightProvider, FlightResult, FlightSearch

_CARRIERS = ["Skyline Air", "BlueJet", "Aurora Airways", "Meridian"]


class OfflineFlightProvider(FlightProvider):
    """Static, route-derived flight options used when Amadeus is unconfigured."""

    name = "offline"
    is_live = False

    async def search(
        self,
        *,
        origin: str | None,
        destination: str,
        depart_date: str | None = None,
        return_date: str | None = None,
        adults: int = 1,
    ) -> FlightSearch:
        seed = sum(ord(c) for c in destination)
        base_price = 180 + (seed % 600)
        org = origin or "your city"
        options = [
            FlightResult(
                airline=_CARRIERS[(seed + i) % len(_CARRIERS)],
                flight_number=f"{_CARRIERS[(seed + i) % len(_CARRIERS)][:2].upper()}{100 + i}",
                origin=org,
                destination=destination,
                departure_time=depart_date,
                duration=f"{4 + (seed % 8)}h {15 * (i % 4)}m",
                stops=i % 2,
                price=float(base_price + i * 60),
                currency="USD",
            )
            for i in range(3)
        ]
        return FlightSearch(
            options=options,
            source=self.name,
            is_live=False,
            note="Estimated options — connect Amadeus for live fares.",
        )
