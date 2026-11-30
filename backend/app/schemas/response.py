"""Standardized API response envelopes.

Every endpoint returns a consistent shape so clients can rely on a single
contract:

    { "success": true, "message": "...", "data": {...}, "meta": {...} }

Errors use the same envelope with ``success: false`` and an ``errors`` list.
Generic typing keeps ``data`` strongly typed per endpoint while preserving the
shared structure.
"""

from typing import Generic, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class APIResponse(BaseModel, Generic[T]):
    """Successful response envelope wrapping a typed ``data`` payload."""

    success: bool = True
    message: str = "Operation completed successfully."
    data: T | None = None
    meta: dict[str, object] | None = None


class ErrorItem(BaseModel):
    """A single error detail (e.g. one invalid field)."""

    field: str | None = Field(default=None, description="Offending field, if applicable.")
    message: str = Field(description="Human-readable error message.")


class ErrorResponse(BaseModel):
    """Error response envelope, mirroring :class:`APIResponse`."""

    success: bool = False
    message: str = "An error occurred."
    errors: list[ErrorItem] | None = None
    meta: dict[str, object] | None = None
