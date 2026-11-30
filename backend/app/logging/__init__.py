"""Structured logging package.

Exposes ``configure_logging`` and the request-ID context variable. Designed so
future LangGraph agent logs integrate into the same structured stream.
"""

from app.logging.context import request_id_ctx
from app.logging.setup import configure_logging

__all__ = ["configure_logging", "request_id_ctx"]
