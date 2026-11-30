"""LLM layer exceptions (provider-agnostic)."""


class LLMError(Exception):
    """Base class for all LLM provider errors."""


class LLMTimeoutError(LLMError):
    """The provider did not respond within the timeout."""


class LLMRateLimitError(LLMError):
    """The provider rate-limited the request."""


class LLMUnavailableError(LLMError):
    """No real provider is available (e.g. running on the Echo placeholder)."""


class LLMInvalidResponseError(LLMError):
    """The provider returned a response that failed validation/parsing."""
