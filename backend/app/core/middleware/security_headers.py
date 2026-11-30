"""Security headers middleware.

Adds a conservative set of response headers that harden the API against common
attacks. Transport (HSTS) and content (CSP) hardening are applied in production
only: HSTS requires HTTPS, and a strict CSP would break the CDN-hosted Swagger UI
served in dev (interactive docs are disabled in production anyway).
"""

from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response

from app.core.config import get_settings

# Always-on, framework-agnostic safe defaults for a JSON API.
_BASE_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "strict-origin-when-cross-origin",
    "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
}

# Production-only hardening (HTTPS assumed; interactive docs disabled).
_PROD_HEADERS = {
    "Strict-Transport-Security": "max-age=63072000; includeSubDomains; preload",
    "Content-Security-Policy": (
        "default-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'"
    ),
}


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Attach security headers to every response."""

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        response = await call_next(request)
        for header, value in _BASE_HEADERS.items():
            response.headers.setdefault(header, value)
        if get_settings().is_production:
            for header, value in _PROD_HEADERS.items():
                response.headers.setdefault(header, value)
        return response
