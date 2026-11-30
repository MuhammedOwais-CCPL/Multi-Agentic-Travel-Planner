"""Centralized exception handlers.

Translate every error into the standardized :class:`ErrorResponse` envelope so
clients always receive a predictable shape. Unexpected exceptions are logged
with their stack trace, but stack traces are never sent to clients.
"""

import logging

from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.exceptions.base import AppException
from app.logging.context import request_id_ctx
from app.schemas.response import ErrorItem, ErrorResponse

logger = logging.getLogger(__name__)


def _meta() -> dict[str, object]:
    """Attach the current request ID to error responses for traceability."""
    return {"request_id": request_id_ctx.get()}


def _json(status_code: int, body: ErrorResponse) -> JSONResponse:
    return JSONResponse(status_code=status_code, content=jsonable_encoder(body))


def register_exception_handlers(app: FastAPI) -> None:
    """Register all exception handlers on the application."""

    @app.exception_handler(AppException)
    async def handle_app_exception(_: Request, exc: AppException) -> JSONResponse:
        return _json(
            exc.status_code,
            ErrorResponse(message=exc.message, errors=exc.errors, meta=_meta()),
        )

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(_: Request, exc: RequestValidationError) -> JSONResponse:
        errors = [
            ErrorItem(
                field=".".join(str(p) for p in err["loc"] if p != "body"),
                message=err["msg"],
            )
            for err in exc.errors()
        ]
        return _json(
            422,
            ErrorResponse(message="Request validation failed.", errors=errors, meta=_meta()),
        )

    @app.exception_handler(StarletteHTTPException)
    async def handle_http_exception(_: Request, exc: StarletteHTTPException) -> JSONResponse:
        message = exc.detail if isinstance(exc.detail, str) else "HTTP error."
        return _json(exc.status_code, ErrorResponse(message=message, meta=_meta()))

    @app.exception_handler(Exception)
    async def handle_unexpected_exception(_: Request, exc: Exception) -> JSONResponse:
        # Log the full stack trace server-side; return a safe, generic message.
        logger.exception("Unhandled exception: %s", exc)
        return _json(
            500,
            ErrorResponse(message="An internal server error occurred.", meta=_meta()),
        )
