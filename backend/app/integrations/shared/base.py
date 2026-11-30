"""Provider contract + typed error hierarchy shared by all travel integrations.

A *provider* wraps exactly one external service (or a deterministic offline
stand-in) behind a small, stable interface. Domain-specific provider interfaces
(``FlightProvider``, ``WeatherProvider``, …) extend :class:`Provider` and add
their own typed methods. The error hierarchy lets tools/agents react to failure
*categories* (auth, rate-limit, timeout, downtime) without knowing the vendor.
"""

from __future__ import annotations

from abc import ABC


class ProviderError(Exception):
    """Base class for every recoverable provider failure.

    Carries the provider ``name`` so logs and fallbacks can attribute the error.
    """

    def __init__(self, message: str, *, provider: str | None = None) -> None:
        super().__init__(message)
        self.provider = provider


class ProviderAuthError(ProviderError):
    """Credentials are missing, invalid, or expired (HTTP 401/403)."""


class ProviderRateLimitError(ProviderError):
    """The provider's rate limit or quota was exceeded (HTTP 429)."""


class ProviderTimeoutError(ProviderError):
    """The provider did not respond within the configured timeout."""


class ProviderUnavailableError(ProviderError):
    """The provider is unreachable or returned a 5xx server error."""


class ProviderResponseError(ProviderError):
    """The provider responded, but the payload was malformed or unexpected."""


class Provider(ABC):
    """Common base for all concrete providers.

    Attributes
    ----------
    name:
        Stable identifier (e.g. ``"amadeus"`` or ``"offline"``) used in logs,
        cache keys, and the ``source`` field surfaced to the frontend.
    is_live:
        ``True`` for real external integrations, ``False`` for deterministic
        offline fallbacks. Lets callers label data as live vs. simulated.
    """

    name: str = "provider"
    is_live: bool = False
