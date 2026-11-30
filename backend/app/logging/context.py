"""Request-scoped logging context.

A context variable carries the current request's ID across the async call stack
so any log record — including future LangGraph agent logs — can be correlated to
the request that triggered it, without threading the ID through every function.
"""

from contextvars import ContextVar

# Default is None for logs emitted outside a request (startup, background jobs).
request_id_ctx: ContextVar[str | None] = ContextVar("request_id", default=None)
