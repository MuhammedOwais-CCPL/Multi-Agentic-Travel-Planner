"""Booking deep-link builders (the metasearch / redirect model).

This app is a travel *planner*, not a booking engine: it shows real options and
then hands the user off to a real booking site (Google Flights for flights,
Booking.com for hotels, Google Maps for places) with the trip details pre-filled.
Payment, ticketing, and liability stay with the external site — exactly how
Google Flights / Kayak / Skyscanner work.

These builders produce only URLs (no network calls), so they work identically
for live and offline providers and never fail a request. When a Booking.com
affiliate id is configured, hotel links carry the partner tag for commission;
otherwise they are plain links. Swapping to affiliate links is config-only.
"""

from __future__ import annotations

from urllib.parse import quote_plus, urlencode

_GOOGLE_FLIGHTS = "https://www.google.com/travel/flights"
_BOOKING_COM = "https://www.booking.com/searchresults.html"
_GOOGLE_MAPS = "https://www.google.com/maps/search/"


def flight_booking_url(
    *,
    origin: str | None,
    destination: str,
    depart_date: str | None = None,
    return_date: str | None = None,
) -> str:
    """Google Flights search pre-filled with the route and dates.

    Google Flights does not expose stable per-offer deep links, so we link to the
    route-level search — honest behaviour that lands the user on a bookable page.
    """
    parts = ["Flights"]
    if origin:
        parts.append(f"from {origin}")
    parts.append(f"to {destination}")
    if depart_date:
        parts.append(f"on {depart_date}")
    if return_date:
        parts.append(f"returning {return_date}")
    query = quote_plus(" ".join(parts))
    return f"{_GOOGLE_FLIGHTS}?q={query}"


def hotel_booking_url(
    *,
    name: str | None,
    destination: str,
    check_in: str | None = None,
    check_out: str | None = None,
    adults: int = 1,
    affiliate_id: str | None = None,
) -> str:
    """Booking.com search pre-filled with the hotel/destination and stay dates."""
    search = f"{name}, {destination}" if name else destination
    params: dict[str, str] = {"ss": search, "group_adults": str(max(1, adults))}
    if check_in:
        params["checkin"] = check_in
    if check_out:
        params["checkout"] = check_out
    if affiliate_id:
        params["aid"] = affiliate_id
    return f"{_BOOKING_COM}?{urlencode(params)}"


def place_maps_url(
    *,
    name: str,
    address: str | None = None,
    latitude: float | None = None,
    longitude: float | None = None,
) -> str:
    """Google Maps link for a place — by coordinates when known, else by name."""
    if latitude is not None and longitude is not None:
        query = f"{latitude},{longitude}"
    else:
        query = name if not address else f"{name} {address}"
    return f"{_GOOGLE_MAPS}?{urlencode({'api': '1', 'query': query})}"
