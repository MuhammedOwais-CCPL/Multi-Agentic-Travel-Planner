"""Tests for the system diagnostics endpoints and core middleware."""

from app.main import create_app
from fastapi.testclient import TestClient

client = TestClient(create_app())


def test_health_returns_standard_envelope() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    body = response.json()
    assert body["success"] is True
    assert body["data"]["status"] == "ok"
    assert "service" in body["data"]
    assert "environment" in body["data"]


def test_ready_reports_components() -> None:
    response = client.get("/ready")

    assert response.status_code == 200
    body = response.json()
    assert body["success"] is True
    component_names = {c["name"] for c in body["data"]["components"]}
    assert {"api", "database", "cache"} <= component_names


def test_version_endpoint() -> None:
    response = client.get("/version")

    assert response.status_code == 200
    body = response.json()
    assert body["data"]["version"]
    assert body["data"]["name"]


def test_request_id_and_security_headers_present() -> None:
    response = client.get("/health")

    assert response.headers.get("x-request-id")
    assert response.headers.get("x-process-time-ms")
    assert response.headers.get("x-content-type-options") == "nosniff"
    assert response.headers.get("x-frame-options") == "DENY"


def test_inbound_request_id_is_echoed() -> None:
    response = client.get("/health", headers={"X-Request-ID": "test-correlation-id"})

    assert response.headers.get("x-request-id") == "test-correlation-id"
