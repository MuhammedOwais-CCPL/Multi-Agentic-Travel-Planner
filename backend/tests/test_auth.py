"""Authentication API tests.

Exercise the full HTTP stack (routes -> service -> repository -> DB) against an
isolated in-memory SQLite database via an ASGI transport. The rate limiter is
disabled so repeated logins in tests don't trip the throttle.
"""

from collections.abc import AsyncGenerator

import app.models  # noqa: F401 - register models on Base.metadata
import pytest_asyncio
from app.core.rate_limit import limiter
from app.db.base import Base
from app.db.session import get_session
from app.main import create_app
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool

_VALID = {
    "email": "traveler@example.com",
    "username": "traveler",
    "password": "Sup3rSecret!",
    "full_name": "Test Traveler",
}


@pytest_asyncio.fixture
async def client() -> AsyncGenerator[AsyncClient, None]:
    engine = create_async_engine(
        "sqlite+aiosqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    factory = async_sessionmaker(engine, expire_on_commit=False)

    async def _override_session() -> AsyncGenerator:
        async with factory() as session:
            yield session

    app = create_app()
    app.dependency_overrides[get_session] = _override_session
    limiter.enabled = False  # don't throttle inside tests

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c

    app.dependency_overrides.clear()
    await engine.dispose()


async def _register(client: AsyncClient, **overrides: object) -> None:
    await client.post("/api/v1/auth/register", json={**_VALID, **overrides})


async def _login_tokens(client: AsyncClient) -> dict[str, str]:
    resp = await client.post(
        "/api/v1/auth/login",
        json={"email": _VALID["email"], "password": _VALID["password"]},
    )
    assert resp.status_code == 200, resp.text
    return resp.json()["data"]


async def test_register_succeeds(client: AsyncClient) -> None:
    resp = await client.post("/api/v1/auth/register", json=_VALID)
    assert resp.status_code == 201, resp.text
    body = resp.json()
    assert body["success"] is True
    assert body["data"]["email"] == _VALID["email"]
    assert "hashed_password" not in body["data"]  # never leak the hash


async def test_register_duplicate_email(client: AsyncClient) -> None:
    await _register(client)
    resp = await client.post("/api/v1/auth/register", json={**_VALID, "username": "other"})
    assert resp.status_code == 409


async def test_register_duplicate_username(client: AsyncClient) -> None:
    await _register(client)
    resp = await client.post("/api/v1/auth/register", json={**_VALID, "email": "other@example.com"})
    assert resp.status_code == 409


async def test_register_validation_errors(client: AsyncClient) -> None:
    resp = await client.post(
        "/api/v1/auth/register",
        json={"email": "not-an-email", "username": "ab", "password": "short"},
    )
    assert resp.status_code == 422


async def test_register_rejects_numeric_name(client: AsyncClient) -> None:
    resp = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "num@example.com",
            "username": "numname",
            "password": "Sup3rSecret",
            "full_name": "12345",
        },
    )
    assert resp.status_code == 422
    assert "number" in resp.text.lower()


async def test_register_accepts_real_name_with_punctuation(client: AsyncClient) -> None:
    resp = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "obrien@example.com",
            "username": "obrien",
            "password": "Sup3rSecret",
            "full_name": "Anne-Marie O'Brien",
        },
    )
    assert resp.status_code == 201
    assert resp.json()["data"]["full_name"] == "Anne-Marie O'Brien"


async def test_login_and_access_me(client: AsyncClient) -> None:
    await _register(client)
    tokens = await _login_tokens(client)

    resp = await client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {tokens['access_token']}"},
    )
    assert resp.status_code == 200
    assert resp.json()["data"]["username"] == _VALID["username"]


async def test_login_wrong_password(client: AsyncClient) -> None:
    await _register(client)
    resp = await client.post(
        "/api/v1/auth/login",
        json={"email": _VALID["email"], "password": "WrongPassword1!"},
    )
    assert resp.status_code == 401


async def test_me_requires_authentication(client: AsyncClient) -> None:
    resp = await client.get("/api/v1/auth/me")
    assert resp.status_code == 401


async def test_refresh_rotates_tokens(client: AsyncClient) -> None:
    await _register(client)
    tokens = await _login_tokens(client)

    resp = await client.post(
        "/api/v1/auth/refresh", json={"refresh_token": tokens["refresh_token"]}
    )
    assert resp.status_code == 200
    new_access = resp.json()["data"]["access_token"]

    me = await client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {new_access}"})
    assert me.status_code == 200


async def test_refresh_rejects_access_token(client: AsyncClient) -> None:
    await _register(client)
    tokens = await _login_tokens(client)
    # Passing an access token where a refresh token is expected must fail.
    resp = await client.post("/api/v1/auth/refresh", json={"refresh_token": tokens["access_token"]})
    assert resp.status_code == 401


async def test_profile_update(client: AsyncClient) -> None:
    await _register(client)
    tokens = await _login_tokens(client)
    headers = {"Authorization": f"Bearer {tokens['access_token']}"}

    resp = await client.patch(
        "/api/v1/auth/me", json={"full_name": "Updated Name"}, headers=headers
    )
    assert resp.status_code == 200
    assert resp.json()["data"]["full_name"] == "Updated Name"
