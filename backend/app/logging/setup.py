"""Structured logging configuration.

Purpose:
    Emit single-line JSON logs to stdout so they are consistent, searchable, and
    ready for production aggregators (Docker/GCP). Every record is automatically
    enriched with the current request ID via a logging filter, which is the
    integration point future agent-execution logs will reuse.

Security:
    Never log secrets or PII (passwords, tokens, API keys). That is a caller
    responsibility documented in the engineering guide.
"""

import json
import logging
import sys
from datetime import UTC, datetime

from app.logging.context import request_id_ctx

# Standard LogRecord attributes; anything else passed via ``extra`` is treated
# as structured context and merged into the JSON output.
_RESERVED = set(logging.makeLogRecord({}).__dict__.keys()) | {"message", "asctime", "request_id"}


class RequestIdFilter(logging.Filter):
    """Inject the current request ID (if any) onto every log record."""

    def filter(self, record: logging.LogRecord) -> bool:
        record.request_id = request_id_ctx.get()
        return True


class JsonFormatter(logging.Formatter):
    """Format log records as compact single-line JSON."""

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, object] = {
            "timestamp": datetime.now(UTC).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "request_id": getattr(record, "request_id", None),
        }

        # Merge any structured context provided via ``extra=...``.
        for key, value in record.__dict__.items():
            if key not in _RESERVED and not key.startswith("_"):
                payload[key] = value

        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)

        return json.dumps(payload, ensure_ascii=False, default=str)


def configure_logging(level: str = "INFO") -> None:
    """Configure root logging with the JSON formatter and request-ID filter.

    Idempotent: existing handlers are cleared first so repeated calls (tests,
    reloads) do not duplicate output.
    """
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter())
    handler.addFilter(RequestIdFilter())

    root = logging.getLogger()
    root.handlers.clear()
    root.addHandler(handler)
    root.setLevel(level.upper())

    # Route uvicorn's loggers through our handler for a single, consistent stream.
    for name in ("uvicorn", "uvicorn.error", "uvicorn.access"):
        logging.getLogger(name).handlers.clear()
        logging.getLogger(name).propagate = True
