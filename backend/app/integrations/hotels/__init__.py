"""Hotel integration (search + normalized offers)."""

from app.integrations.hotels.base import HotelProvider, HotelResult, HotelSearch
from app.integrations.hotels.factory import create_hotel_provider

__all__ = ["HotelProvider", "HotelResult", "HotelSearch", "create_hotel_provider"]
