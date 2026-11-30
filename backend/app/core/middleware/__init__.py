"""Middleware package.

Provides ``register_middleware`` which installs the production middleware stack
in a deliberate order. Starlette executes middleware in the **reverse** of the
order they are added (the last added is the outermost). We therefore add from
innermost to outermost so the resulting request flow is:

    SecurityHeaders → CORS → TrustedHost → GZip → RequestContext → route

RequestContext is outermost so it can time the whole pipeline and ensure every
log line and response carries the request ID.
"""

from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware
from starlette.middleware.gzip import GZipMiddleware
from starlette.middleware.trustedhost import TrustedHostMiddleware

from app.core.config import Settings
from app.core.cors import get_cors_config
from app.core.middleware.request_context import RequestContextMiddleware
from app.core.middleware.security_headers import SecurityHeadersMiddleware

__all__ = ["register_middleware", "RequestContextMiddleware", "SecurityHeadersMiddleware"]


def register_middleware(app: FastAPI, settings: Settings) -> None:
    """Install the middleware stack (see module docstring for ordering)."""
    # Added first → innermost.
    app.add_middleware(SecurityHeadersMiddleware)

    app.add_middleware(CORSMiddleware, **get_cors_config(settings))

    app.add_middleware(TrustedHostMiddleware, allowed_hosts=settings.allowed_hosts_list)

    app.add_middleware(GZipMiddleware, minimum_size=1000)

    # Added last → outermost.
    app.add_middleware(RequestContextMiddleware)
