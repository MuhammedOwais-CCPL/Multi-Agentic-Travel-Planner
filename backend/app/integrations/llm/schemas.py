"""Provider-agnostic LLM request/response value objects."""

from dataclasses import dataclass

from pydantic import BaseModel


@dataclass(frozen=True)
class TokenUsage:
    """Token accounting for one or more LLM calls."""

    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0

    def __add__(self, other: "TokenUsage") -> "TokenUsage":
        return TokenUsage(
            prompt_tokens=self.prompt_tokens + other.prompt_tokens,
            completion_tokens=self.completion_tokens + other.completion_tokens,
            total_tokens=self.total_tokens + other.total_tokens,
        )


@dataclass
class LLMResponse:
    """A free-text completion plus metadata."""

    text: str
    usage: TokenUsage
    model: str
    latency_ms: float


@dataclass
class StructuredResult:
    """A validated structured completion (``data`` is a Pydantic model)."""

    data: BaseModel
    usage: TokenUsage
    model: str
    latency_ms: float
