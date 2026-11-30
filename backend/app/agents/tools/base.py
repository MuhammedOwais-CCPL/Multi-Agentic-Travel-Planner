"""Tool interface for agents.

Tools are how agents reach the outside world. Each tool sits above the provider
layer (Agent → Tool → Provider → External API) and owns a *primary* provider
plus an *offline* fallback. ``call_with_fallback`` runs the primary and, on any
typed :class:`ProviderError`, transparently degrades to the offline provider so a
provider outage never breaks a planning run — it just yields estimated data.
"""

from __future__ import annotations

import logging
from abc import ABC, abstractmethod
from collections.abc import Awaitable, Callable
from typing import Any, Generic, TypeVar

from pydantic import BaseModel

from app.integrations.shared.base import ProviderError

logger = logging.getLogger("app.agents.tools")

InputT = TypeVar("InputT", bound=BaseModel)
OutputT = TypeVar("OutputT", bound=BaseModel)
ProviderT = TypeVar("ProviderT")
ResultT = TypeVar("ResultT")


class ToolError(Exception):
    """Base error for tool execution."""


class ToolNotImplementedError(ToolError):
    """Raised when a tool's provider is not yet connected."""


async def call_with_fallback(
    *,
    tool: str,
    primary: ProviderT,
    offline: ProviderT,
    op: Callable[[ProviderT], Awaitable[ResultT]],
) -> ResultT:
    """Run ``op`` against the primary provider; fall back to offline on failure.

    Returns the primary result when it succeeds. On any :class:`ProviderError`
    (auth, rate-limit, timeout, downtime, malformed response) it logs and retries
    the same operation against the offline provider, guaranteeing a usable result.
    """
    try:
        return await op(primary)
    except ProviderError as exc:
        logger.warning(
            "tool %s: provider %r failed (%s); using offline fallback",
            tool,
            getattr(primary, "name", "?"),
            exc,
        )
        return await op(offline)


class Tool(ABC, Generic[InputT, OutputT]):
    """A typed, async capability an agent can invoke."""

    name: str = "tool"
    description: str = ""
    input_schema: type[BaseModel]
    output_schema: type[BaseModel]

    @abstractmethod
    async def run(self, payload: InputT) -> OutputT:
        """Execute the tool with validated input, returning validated output."""

    def describe(self) -> dict[str, Any]:
        """Machine-readable spec (for tool-calling / docs)."""
        return {
            "name": self.name,
            "description": self.description,
            "input_schema": self.input_schema.model_json_schema(),
            "output_schema": self.output_schema.model_json_schema(),
        }
