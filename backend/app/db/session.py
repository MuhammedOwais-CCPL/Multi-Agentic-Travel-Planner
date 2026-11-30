"""Async database session management.

Purpose:
    Lazily construct a SQLAlchemy async engine and session factory, and expose
    a FastAPI dependency that yields a request-scoped session.

Design notes:
    - The engine is created lazily (on first use) so the application can boot
      without a configured database during early sprints. If ``DATABASE_URL``
      is unset, calling ``get_session`` raises a clear, intentional error
      rather than failing obscurely.
    - Sessions are provided via dependency injection (``get_session``) so
      endpoints and services never construct their own connections — this keeps
      the persistence layer swappable and testable.
"""

import logging
from collections.abc import AsyncGenerator
from functools import lru_cache

from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.core.config import get_settings

logger = logging.getLogger(__name__)


@lru_cache
def get_engine() -> AsyncEngine:
    """Create (once) and return the async SQLAlchemy engine.

    Connection pooling is configured for production resilience:
    - ``pool_pre_ping`` checks connections before use, transparently recovering
      from dropped connections (e.g. database restarts, idle timeouts).
    - ``pool_size`` / ``max_overflow`` bound concurrent connections.
    - ``pool_recycle`` proactively replaces long-lived connections.

    Raises:
        RuntimeError: If ``DATABASE_URL`` is not configured. This is deliberate
            — it surfaces misconfiguration explicitly instead of silently
            using a fake/in-memory database.
    """
    settings = get_settings()
    if not settings.database_url:
        raise RuntimeError(
            "DATABASE_URL is not configured. Set it in the environment before using the database."
        )
    return create_async_engine(
        settings.database_url,
        echo=settings.debug,
        future=True,
        pool_pre_ping=True,
        pool_size=10,
        max_overflow=20,
        pool_recycle=1800,
    )


@lru_cache
def get_session_factory() -> async_sessionmaker[AsyncSession]:
    """Return a cached session factory bound to the async engine."""
    return async_sessionmaker(bind=get_engine(), expire_on_commit=False)


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency that yields a request-scoped async session.

    The session is always closed when the request finishes, even on error.
    """
    factory = get_session_factory()
    async with factory() as session:
        yield session


async def check_database() -> bool:
    """Return True if the database is reachable, False otherwise.

    Runs a trivial ``SELECT 1``. Used by the readiness probe so the result
    reflects real connectivity. Never raises — failures are logged and reported
    as "not ready" so the endpoint degrades gracefully.
    """
    try:
        engine = get_engine()
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        return True
    except Exception as exc:  # noqa: BLE001 - readiness must not propagate errors
        logger.warning("database readiness check failed: %s", exc)
        return False
