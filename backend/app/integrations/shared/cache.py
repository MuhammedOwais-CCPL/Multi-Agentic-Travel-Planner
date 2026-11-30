"""Response cache for provider calls — Redis when configured, else in-process.

Why cache provider responses?
- Travel data (FX rates, weather, hotel lists) changes slowly relative to how
  often agents ask for it; caching cuts latency and protects free-tier quotas.
- It also deduplicates identical concurrent requests within the TTL window.

Design:
- A single ``ProviderCache`` interface with ``get_json``/``set_json``.
- ``RedisProviderCache`` uses ``redis.asyncio`` (shared across processes) when a
  ``REDIS_URL`` is set; on any Redis error it degrades gracefully (treats as a
  miss) so a cache outage never breaks a request.
- ``InMemoryProviderCache`` is the keyless fallback: a per-process dict with
  expiry, used in dev/tests and whenever Redis is absent.
- ``make_key`` builds a stable, namespaced key by hashing the call parameters.
"""

from __future__ import annotations

import hashlib
import json
import logging
import time
from typing import Any, Protocol

from app.core.config import Settings, get_settings

logger = logging.getLogger("app.providers.cache")


def make_key(namespace: str, payload: dict[str, Any]) -> str:
    """Build a deterministic cache key from a namespace + call parameters."""
    blob = json.dumps(payload, sort_keys=True, default=str)
    digest = hashlib.sha256(blob.encode("utf-8")).hexdigest()[:32]
    return f"provider:{namespace}:{digest}"


class ProviderCache(Protocol):
    """Minimal async cache contract used by providers."""

    async def get_json(self, key: str) -> dict[str, Any] | None: ...

    async def set_json(self, key: str, value: dict[str, Any], ttl_seconds: int) -> None: ...


class InMemoryProviderCache:
    """Per-process TTL cache. No external dependency; used when Redis is unset."""

    def __init__(self) -> None:
        self._store: dict[str, tuple[float, dict[str, Any]]] = {}

    async def get_json(self, key: str) -> dict[str, Any] | None:
        entry = self._store.get(key)
        if entry is None:
            return None
        expires_at, value = entry
        if expires_at < time.monotonic():
            self._store.pop(key, None)
            return None
        return value

    async def set_json(self, key: str, value: dict[str, Any], ttl_seconds: int) -> None:
        if ttl_seconds <= 0:
            return
        self._store[key] = (time.monotonic() + ttl_seconds, value)


class RedisProviderCache:
    """Redis-backed cache that degrades to a miss on any backend error."""

    def __init__(self, redis_url: str) -> None:
        # Imported lazily so the dependency is only required when Redis is used.
        import redis.asyncio as redis

        self._redis = redis.from_url(redis_url, encoding="utf-8", decode_responses=True)

    async def get_json(self, key: str) -> dict[str, Any] | None:
        try:
            raw = await self._redis.get(key)
        except Exception as exc:  # noqa: BLE001 — cache must never break a request
            logger.warning("redis cache get failed (%s); treating as miss", exc)
            return None
        if raw is None:
            return None
        try:
            value: dict[str, Any] = json.loads(raw)
        except ValueError:
            return None
        return value

    async def set_json(self, key: str, value: dict[str, Any], ttl_seconds: int) -> None:
        if ttl_seconds <= 0:
            return
        try:
            await self._redis.set(key, json.dumps(value, default=str), ex=ttl_seconds)
        except Exception as exc:  # noqa: BLE001 — cache must never break a request
            logger.warning("redis cache set failed (%s); skipping", exc)


# Process-wide singleton so the in-memory cache (and the Redis pool) persist
# across requests. Tests can pass their own cache into providers directly.
_cache: ProviderCache | None = None


async def ping_redis(redis_url: str) -> bool:
    """Return True if Redis answers a PING, False on any error (never raises)."""
    try:
        import redis.asyncio as redis

        client = redis.from_url(redis_url, encoding="utf-8", decode_responses=True)
        try:
            return bool(await client.ping())
        finally:
            await client.aclose()
    except Exception as exc:  # noqa: BLE001 - readiness must not propagate errors
        logger.warning("redis readiness ping failed: %s", exc)
        return False


def get_provider_cache(settings: Settings | None = None) -> ProviderCache:
    """Return the shared provider cache (Redis when ``REDIS_URL`` is set)."""
    global _cache
    if _cache is not None:
        return _cache

    settings = settings or get_settings()
    if settings.redis_url:
        try:
            _cache = RedisProviderCache(settings.redis_url)
            logger.info("using Redis provider cache")
            return _cache
        except Exception as exc:  # noqa: BLE001 — fall back rather than crash
            logger.warning("redis cache unavailable (%s); using in-memory cache", exc)

    logger.info("using in-memory provider cache (no REDIS_URL configured)")
    _cache = InMemoryProviderCache()
    return _cache
