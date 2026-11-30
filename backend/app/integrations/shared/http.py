"""A thin, resilient async HTTP client shared by live providers.

Wraps ``httpx.AsyncClient`` with:
- a configured timeout,
- bounded retries with backoff for transient failures (timeouts / 5xx / 429),
- translation of transport + status errors into the typed ``ProviderError``
  hierarchy, so providers (and the tools above them) handle *categories* of
  failure instead of vendor-specific exceptions.

Each provider owns one ``HttpClient`` (one connection pool, reused across calls).
"""

from __future__ import annotations

import asyncio
import logging
from typing import Any

import httpx

from app.integrations.shared.base import (
    ProviderAuthError,
    ProviderRateLimitError,
    ProviderResponseError,
    ProviderTimeoutError,
    ProviderUnavailableError,
)

logger = logging.getLogger("app.providers.http")

# Status codes worth retrying (transient): rate limit + server errors.
_RETRYABLE_STATUS = {429, 500, 502, 503, 504}


class HttpClient:
    """Reusable async HTTP client with retry + typed error translation."""

    def __init__(
        self,
        *,
        provider: str,
        base_url: str = "",
        timeout: float = 12.0,
        max_retries: int = 2,
        default_headers: dict[str, str] | None = None,
    ) -> None:
        self._provider = provider
        self._max_retries = max(0, max_retries)
        self._client = httpx.AsyncClient(
            base_url=base_url,
            timeout=timeout,
            headers=default_headers or {},
        )

    async def aclose(self) -> None:
        """Close the underlying connection pool."""
        await self._client.aclose()

    async def request_json(
        self,
        method: str,
        url: str,
        *,
        params: dict[str, Any] | None = None,
        data: dict[str, Any] | None = None,
        json: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        """Perform a request and return the decoded JSON body.

        Retries transient failures with exponential backoff; raises a typed
        :class:`ProviderError` subclass on terminal failure.
        """
        last_exc: Exception | None = None
        for attempt in range(self._max_retries + 1):
            try:
                response = await self._client.request(
                    method, url, params=params, data=data, json=json, headers=headers
                )
            except httpx.TimeoutException as exc:
                last_exc = exc
                logger.warning(
                    "provider %s timeout (attempt %d/%d): %s",
                    self._provider,
                    attempt + 1,
                    self._max_retries + 1,
                    url,
                )
                if attempt < self._max_retries:
                    await self._backoff(attempt)
                    continue
                raise ProviderTimeoutError(
                    f"{self._provider} request timed out", provider=self._provider
                ) from exc
            except httpx.HTTPError as exc:
                last_exc = exc
                logger.warning("provider %s transport error: %s", self._provider, exc)
                if attempt < self._max_retries:
                    await self._backoff(attempt)
                    continue
                raise ProviderUnavailableError(
                    f"{self._provider} is unreachable", provider=self._provider
                ) from exc

            if response.status_code in _RETRYABLE_STATUS and attempt < self._max_retries:
                logger.warning(
                    "provider %s returned %d, retrying", self._provider, response.status_code
                )
                await self._backoff(attempt)
                continue

            return self._handle_response(response)

        # Exhausted retries without returning (defensive — loop normally returns).
        raise ProviderUnavailableError(
            f"{self._provider} failed after retries", provider=self._provider
        ) from last_exc

    def _handle_response(self, response: httpx.Response) -> dict[str, Any]:
        """Map status codes to typed errors; decode JSON on success."""
        code = response.status_code
        if code in (401, 403):
            raise ProviderAuthError(
                f"{self._provider} authentication failed ({code})", provider=self._provider
            )
        if code == 429:
            raise ProviderRateLimitError(
                f"{self._provider} rate limit exceeded", provider=self._provider
            )
        if code >= 500:
            raise ProviderUnavailableError(
                f"{self._provider} server error ({code})", provider=self._provider
            )
        if code >= 400:
            raise ProviderResponseError(
                f"{self._provider} rejected the request ({code}): {response.text[:200]}",
                provider=self._provider,
            )
        try:
            payload: dict[str, Any] = response.json()
        except ValueError as exc:
            raise ProviderResponseError(
                f"{self._provider} returned non-JSON response", provider=self._provider
            ) from exc
        return payload

    @staticmethod
    async def _backoff(attempt: int) -> None:
        """Exponential backoff: 0.25s, 0.5s, 1s, … capped at 2s."""
        await asyncio.sleep(min(2.0, 0.25 * (2**attempt)))
