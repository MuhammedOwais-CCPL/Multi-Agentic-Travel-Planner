"""Import every specialist agent so its ``@register`` decorator runs.

Importing this module populates the agent registry. The graph imports it once;
tests can import it to ensure the full team is available.
"""

from app.agents import (  # noqa: F401  (imported for registration side-effects)
    budget,
    concierge,
    destination,
    flight,
    hotel,
    memory,
    planner,
    restaurant,
    transport,
    weather,
)
