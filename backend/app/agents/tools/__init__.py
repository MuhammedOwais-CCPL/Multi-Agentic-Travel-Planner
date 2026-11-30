"""Agent tools package.

Typed tools agents use to reach external providers through the layered contract
(Agent → Tool → Provider → External API). A :class:`ToolBox` bundles the tools
for a run and is carried on the execution context; each tool degrades to an
offline provider on failure, so the app stays functional with or without keys.
"""

from app.agents.tools.base import (
    Tool,
    ToolError,
    ToolNotImplementedError,
    call_with_fallback,
)
from app.agents.tools.catalog import (
    CurrencyTool,
    FlightSearchTool,
    HotelSearchTool,
    PlaceSearchTool,
    WeatherTool,
)
from app.agents.tools.toolbox import ToolBox, create_toolbox


def available_tools(settings: object | None = None) -> list[dict[str, object]]:
    """Return machine-readable specs for all tools (built from current settings)."""
    return create_toolbox().describe()


__all__ = [
    "CurrencyTool",
    "FlightSearchTool",
    "HotelSearchTool",
    "PlaceSearchTool",
    "Tool",
    "ToolBox",
    "ToolError",
    "ToolNotImplementedError",
    "WeatherTool",
    "available_tools",
    "call_with_fallback",
    "create_toolbox",
]
