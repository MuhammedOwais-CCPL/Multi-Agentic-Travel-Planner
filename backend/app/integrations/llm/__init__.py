"""LLM integration package.

Layered: agents → LLMService → LLMProvider → (Gemini | Echo). Import the service
and factory from here.
"""

from app.integrations.llm.base import LLMProvider
from app.integrations.llm.exceptions import (
    LLMError,
    LLMInvalidResponseError,
    LLMRateLimitError,
    LLMTimeoutError,
    LLMUnavailableError,
)
from app.integrations.llm.factory import create_provider
from app.integrations.llm.schemas import LLMResponse, StructuredResult, TokenUsage
from app.integrations.llm.service import LLMService


def create_llm_service(timeout: float = 45.0, max_retries: int = 2) -> LLMService:
    """Build an LLMService backed by the configured provider."""
    return LLMService(create_provider(), timeout=timeout, max_retries=max_retries)


__all__ = [
    "LLMError",
    "LLMInvalidResponseError",
    "LLMProvider",
    "LLMRateLimitError",
    "LLMResponse",
    "LLMService",
    "LLMTimeoutError",
    "LLMUnavailableError",
    "StructuredResult",
    "TokenUsage",
    "create_llm_service",
    "create_provider",
]
