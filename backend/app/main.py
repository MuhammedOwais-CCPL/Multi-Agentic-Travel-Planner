"""FastAPI application entrypoint.

Builds and configures the application via an application factory. The factory
pattern keeps construction explicit and testable (tests build a fresh app with
overridden settings, free of import side effects).

Wiring performed here (Sprint 1.2 foundation):
    1. Structured logging.
    2. FastAPI instance with customized OpenAPI metadata.
    3. Production middleware stack (ordered, see app.core.middleware).
    4. Centralized exception handlers.
    5. System diagnostics router + the (empty) versioned API router.
"""

import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from slowapi.errors import RateLimitExceeded

from app.api import system
from app.api.v1.router import api_v1_router
from app.core.config import Settings, get_settings
from app.core.middleware import register_middleware
from app.core.rate_limit import limiter
from app.exceptions import register_exception_handlers
from app.logging import configure_logging
from app.logging.context import request_id_ctx
from app.schemas.response import ErrorResponse

logger = logging.getLogger(__name__)


def _rate_limit_handler(_: Request, exc: RateLimitExceeded) -> JSONResponse:
    """Return the standardized error envelope for throttled requests (HTTP 429)."""
    body = ErrorResponse(
        message=f"Rate limit exceeded: {exc.detail}",
        meta={"request_id": request_id_ctx.get()},
    )
    return JSONResponse(status_code=429, content=body.model_dump())


def create_app(settings: Settings | None = None) -> FastAPI:
    """Create and configure a FastAPI application instance.

    Args:
        settings: Optional settings override (used in tests). Defaults to the
            cached, environment-derived settings.
    """
    settings = settings or get_settings()
    configure_logging(settings.log_level if not settings.debug else "DEBUG")

    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description=settings.app_description,
        # Hide interactive docs in production.
        docs_url="/docs" if settings.docs_enabled else None,
        redoc_url="/redoc" if settings.docs_enabled else None,
        openapi_url="/openapi.json" if settings.docs_enabled else None,
        contact={"name": settings.contact_name, "email": settings.contact_email},
        license_info={"name": settings.license_name},
        openapi_tags=[
            {"name": "system", "description": "Liveness, readiness, and version diagnostics."},
        ],
    )

    # Rate limiting: attach the limiter and its standardized 429 handler.
    app.state.limiter = limiter
    # Starlette types handlers as (Request, Exception); our handler narrows to
    # RateLimitExceeded, which is correct at runtime.
    app.add_exception_handler(RateLimitExceeded, _rate_limit_handler)  # type: ignore[arg-type]

    register_middleware(app, settings)
    register_exception_handlers(app)

    # Root-level infrastructure diagnostics.
    app.include_router(system.router)
    # Versioned feature surface (empty for now; features mount here later).
    app.include_router(api_v1_router, prefix=settings.api_v1_prefix)

    logger.info(
        "application initialised",
        extra={"environment": settings.environment.value, "version": settings.app_version},
    )
    return app


# Module-level instance used by the ASGI server (uvicorn app.main:app).
app = create_app()
