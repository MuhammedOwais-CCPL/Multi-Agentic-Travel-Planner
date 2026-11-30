"""Agent registry + factory.

A decorator registers each agent class by ``name``; the factory instantiates
agents with an injected provider. This makes adding a new agent a one-line
change (decorate the class) and lets the graph build the team dynamically.
"""

from app.agents.base import BaseAgent
from app.integrations.llm import LLMService

_REGISTRY: dict[str, type[BaseAgent]] = {}


def register(cls: type[BaseAgent]) -> type[BaseAgent]:
    """Class decorator that registers a concrete agent by its ``name``."""
    _REGISTRY[cls.name] = cls
    return cls


def available() -> list[str]:
    """Return the sorted names of all registered agents."""
    return sorted(_REGISTRY)


def create_agent(name: str, llm: LLMService) -> BaseAgent:
    """Instantiate a single registered agent with the shared LLM service."""
    if name not in _REGISTRY:
        raise KeyError(f"Unknown agent: {name!r}. Available: {available()}")
    return _REGISTRY[name](llm)


def create_agents(names: list[str], llm: LLMService) -> dict[str, BaseAgent]:
    """Instantiate several registered agents, keyed by name."""
    return {name: create_agent(name, llm) for name in names}
