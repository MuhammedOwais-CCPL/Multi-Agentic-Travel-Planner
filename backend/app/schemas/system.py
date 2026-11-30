"""Schemas for the system / diagnostics endpoints."""

from pydantic import BaseModel


class HealthData(BaseModel):
    """Liveness payload — confirms the process is up."""

    status: str = "ok"
    service: str
    environment: str


class ComponentStatus(BaseModel):
    """Readiness of a single dependency."""

    name: str
    status: str  # "ok" | "not_configured" | "error"


class ReadinessData(BaseModel):
    """Readiness payload — confirms the app can serve traffic."""

    ready: bool
    components: list[ComponentStatus]


class VersionData(BaseModel):
    """Build/version metadata."""

    name: str
    version: str
    environment: str
