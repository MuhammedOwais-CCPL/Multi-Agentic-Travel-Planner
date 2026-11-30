"""Tests for centralized error handling and standardized error responses."""

from app.exceptions import NotFoundError
from app.main import create_app
from fastapi import APIRouter
from fastapi.testclient import TestClient


def test_unknown_route_returns_standard_error_envelope() -> None:
    client = TestClient(create_app())

    response = client.get("/does-not-exist")

    assert response.status_code == 404
    body = response.json()
    assert body["success"] is False
    assert "message" in body
    assert body["meta"]["request_id"]  # correlation id attached


def test_app_exception_is_translated_to_standard_response() -> None:
    # Build an app with a temporary route that raises a domain exception, to
    # verify the AppException handler produces the standardized envelope.
    app = create_app()
    router = APIRouter()

    @router.get("/boom")
    async def boom() -> None:
        raise NotFoundError("Trip not found.")

    app.include_router(router)
    client = TestClient(app)

    response = client.get("/boom")

    assert response.status_code == 404
    body = response.json()
    assert body["success"] is False
    assert body["message"] == "Trip not found."
