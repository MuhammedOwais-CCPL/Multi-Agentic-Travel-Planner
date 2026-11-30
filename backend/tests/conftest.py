"""Shared pytest fixtures.

Database tests run against an in-memory SQLite database (via aiosqlite) — a
fast, isolated "test database configuration" that needs no running Postgres.
The ORM uses portable types (generic ``Uuid``, ``JSON``, ``Numeric``) so the
same models work on both SQLite (tests) and PostgreSQL (runtime).
"""

from collections.abc import AsyncGenerator, Iterator

import app.integrations.vectorstore.factory as vectorstore_factory
import app.models  # noqa: F401 - register all models on Base.metadata
import pytest
import pytest_asyncio
from app.core.config import get_settings
from app.db.base import Base
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine


@pytest.fixture(autouse=True)
def hermetic_providers(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """Keep the unit suite network-free and deterministic.

    A developer's ``.env`` may carry live GEMINI / PINECONE keys, which would
    otherwise make services reach real Gemini + Pinecone during tests — slow,
    flaky, and divergent from CI (which has no keys). This clears those keys on
    the cached settings and resets the vector-store singleton so every test uses
    the in-memory vector store + hashing embeddings + Echo LLM, exactly as CI
    runs. Tests that inject their own provider/store are unaffected.
    """
    settings = get_settings()
    monkeypatch.setattr(settings, "gemini_api_key", "", raising=False)
    monkeypatch.setattr(settings, "pinecone_api_key", "", raising=False)
    monkeypatch.setattr(vectorstore_factory, "_store", None, raising=False)
    yield
    vectorstore_factory._store = None


@pytest_asyncio.fixture
async def session() -> AsyncGenerator[AsyncSession, None]:
    """Yield an async session backed by a fresh in-memory SQLite database."""
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    factory = async_sessionmaker(engine, expire_on_commit=False)
    async with factory() as session:
        yield session

    await engine.dispose()
