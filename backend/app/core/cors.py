"""CORS configuration.

Centralizes Cross-Origin Resource Sharing rules so they are explicit, env-driven,
and production-safe. Allowed origins come from ``BACKEND_CORS_ORIGINS`` (comma-
separated) — set your real frontend origin(s) in each environment.

Security: the CORS spec forbids combining ``allow_origins=["*"]`` with
``allow_credentials=True``. If origins are the wildcard we therefore disable
credentials automatically, so a misconfiguration can't silently weaken security.
"""

from typing import Any

from app.core.config import Settings


def get_cors_config(settings: Settings) -> dict[str, Any]:
    """Return keyword arguments for Starlette's ``CORSMiddleware``."""
    origins = settings.cors_origins_list or ["*"]
    is_wildcard = origins == ["*"]
    return {
        "allow_origins": origins,
        # Never pair wildcard origins with credentials (browser/spec rule).
        "allow_credentials": not is_wildcard,
        "allow_methods": ["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        "allow_headers": ["*"],
        "expose_headers": ["X-Request-ID", "X-Process-Time-Ms"],
        "max_age": 600,
    }
