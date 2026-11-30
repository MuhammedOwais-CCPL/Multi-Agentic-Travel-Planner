"""Deterministic offline currency provider (no network).

Uses a small static table of approximate USD cross-rates. Clearly labelled as
non-live so the rest of the system (and the UI) can show "estimated". Keeps the
app fully functional with zero configuration; the real provider needs no key,
so this is mostly a safety net for offline/test environments.
"""

from __future__ import annotations

from app.integrations.currency.base import ConversionResult, CurrencyProvider

# Approximate units of currency per 1 USD. Indicative only — not live rates.
_USD_RATES: dict[str, float] = {
    "USD": 1.0,
    "EUR": 0.92,
    "GBP": 0.79,
    "JPY": 157.0,
    "AUD": 1.51,
    "CAD": 1.36,
    "CHF": 0.89,
    "CNY": 7.24,
    "INR": 83.4,
    "AED": 3.67,
    "SGD": 1.35,
    "THB": 36.5,
    "TRY": 32.5,
    "MXN": 17.1,
    "BRL": 5.1,
    "ZAR": 18.6,
    "NZD": 1.64,
    "SEK": 10.6,
    "NOK": 10.7,
    "KRW": 1370.0,
}


class OfflineCurrencyProvider(CurrencyProvider):
    """Static-table FX conversion used when the live endpoint is unreachable."""

    name = "offline"
    is_live = False

    async def convert(
        self, amount: float, from_currency: str, to_currency: str
    ) -> ConversionResult:
        src = from_currency.upper()
        dst = to_currency.upper()
        src_per_usd = _USD_RATES.get(src, 1.0)
        dst_per_usd = _USD_RATES.get(dst, 1.0)
        # Convert source -> USD -> destination.
        rate = dst_per_usd / src_per_usd
        return ConversionResult(
            amount=amount,
            converted=round(amount * rate, 2),
            rate=round(rate, 6),
            from_currency=src,
            to_currency=dst,
            source=self.name,
            is_live=False,
        )
