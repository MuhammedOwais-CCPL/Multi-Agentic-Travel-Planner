"""System / diagnostics endpoints.

Liveness, readiness, and version probes for orchestrators (Docker, GCP, load
balancers) and operators. These are infrastructure endpoints (not business
features) and live at the root, following common conventions, while all feature
endpoints live under the versioned ``/api/v1`` prefix.

All responses use the standardized :class:`APIResponse` envelope.
"""

from fastapi import APIRouter

from app.core.dependencies import SettingsDep
from app.db.session import check_database
from app.integrations.shared.cache import ping_redis
from app.schemas.response import APIResponse
from app.schemas.system import (
    ComponentStatus,
    HealthData,
    ReadinessData,
    VersionData,
)

router = APIRouter(tags=["system"])


@router.get("/health", response_model=APIResponse[HealthData], summary="Liveness probe")
async def health(settings: SettingsDep) -> APIResponse[HealthData]:
    """Confirm the process is running. Does not touch external dependencies."""
    return APIResponse(
        message="Service is healthy.",
        data=HealthData(
            status="ok",
            service=settings.app_name,
            environment=settings.environment.value,
        ),
    )


@router.get("/ready", response_model=APIResponse[ReadinessData], summary="Readiness probe")
async def ready(settings: SettingsDep) -> APIResponse[ReadinessData]:
    """Report whether the app can serve traffic.

    When ``DATABASE_URL`` is configured, the database is actively pinged
    (``SELECT 1``); when ``REDIS_URL`` is configured, Redis is actively pinged.
    An unreachable configured dependency makes the service report not-ready.
    """
    if settings.database_url:
        db_status = "ok" if await check_database() else "error"
    else:
        db_status = "not_configured"

    if settings.redis_url:
        cache_status = "ok" if await ping_redis(settings.redis_url) else "error"
    else:
        cache_status = "not_configured"

    components = [
        ComponentStatus(name="api", status="ok"),
        ComponentStatus(name="database", status=db_status),
        ComponentStatus(name="cache", status=cache_status),
    ]
    # "error" => not ready; "ok"/"not_configured" are acceptable.
    ready_state = all(c.status in {"ok", "not_configured"} for c in components)
    return APIResponse(
        message="Service is ready." if ready_state else "Service is not ready.",
        data=ReadinessData(ready=ready_state, components=components),
    )


@router.get("/version", response_model=APIResponse[VersionData], summary="Build version")
async def version(settings: SettingsDep) -> APIResponse[VersionData]:
    """Return build/version metadata."""
    return APIResponse(
        message="Version information.",
        data=VersionData(
            name=settings.app_name,
            version=settings.app_version,
            environment=settings.environment.value,
        ),
    )
