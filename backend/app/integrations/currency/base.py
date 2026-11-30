"""Currency provider interface + normalized result."""

from __future__ import annotations

from abc import abstractmethod

from pydantic import BaseModel

from app.integrations.shared.base import Provider


class ConversionResult(BaseModel):
    """Normalized currency-conversion result (provider-agnostic)."""

    amount: float
    converted: float
    rate: float
    from_currency: str
    to_currency: str
    source: str  # provider name, e.g. "open.er-api.com" or "offline"
    is_live: bool


class CurrencyProvider(Provider):
    """Converts an amount between two ISO-4217 currency codes."""

    @abstractmethod
    async def convert(
        self, amount: float, from_currency: str, to_currency: str
    ) -> ConversionResult:
        """Convert ``amount`` from one currency to another."""
