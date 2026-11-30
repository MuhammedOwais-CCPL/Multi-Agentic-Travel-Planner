"""Execution-metrics persistence.

Best-effort recording of per-run LLM usage/cost into ``execution_metrics``.
Never raises — metrics are observability, not part of the user-facing result, so
a failure here is logged and swallowed.
"""

import logging
import uuid
from decimal import Decimal
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.execution_metric import ExecutionMetric

logger = logging.getLogger("app.metrics")


async def record_run_metrics(
    session: AsyncSession, *, envelope: dict[str, Any], user_id: str | None = None
) -> None:
    """Persist token usage + estimated cost for one planning run."""
    try:
        usage = envelope.get("usage", {}) or {}
        metric = ExecutionMetric(
            execution_id=str(envelope.get("execution_id", "")),
            user_id=uuid.UUID(user_id) if user_id else None,
            model=str(envelope.get("model", "")),
            llm_enabled=bool(envelope.get("llm_enabled", False)),
            prompt_tokens=int(usage.get("prompt_tokens", 0)),
            completion_tokens=int(usage.get("completion_tokens", 0)),
            total_tokens=int(usage.get("total_tokens", 0)),
            estimated_cost_usd=Decimal(str(usage.get("estimated_cost_usd", 0) or 0)),
        )
        session.add(metric)
        await session.commit()
    except Exception as exc:  # noqa: BLE001 - metrics must never break a request
        logger.warning("failed to record execution metrics: %s", exc)
        await session.rollback()
