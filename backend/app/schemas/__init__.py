"""Pydantic schemas package.

Holds request/response models (API contracts), kept separate from ORM models so
the wire format can evolve independently of the database.
"""

from app.schemas.response import APIResponse, ErrorItem, ErrorResponse

__all__ = ["APIResponse", "ErrorItem", "ErrorResponse"]
