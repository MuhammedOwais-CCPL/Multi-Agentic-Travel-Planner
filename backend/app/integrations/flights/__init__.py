"""Flight integration (search + normalized offers)."""

from app.integrations.flights.base import FlightProvider, FlightResult, FlightSearch
from app.integrations.flights.factory import create_flight_provider

__all__ = ["FlightProvider", "FlightResult", "FlightSearch", "create_flight_provider"]
