"""Agent error types.

Framework-agnostic (no FastAPI/web imports) so agents and the graph stay
testable. The supervisor catches these and records a failed ``AgentResult``
rather than crashing the whole run.
"""


class AgentError(Exception):
    """Raised when an agent cannot complete its work.

    Attributes:
        agent: Name of the agent that failed.
    """

    def __init__(self, agent: str, message: str) -> None:
        self.agent = agent
        super().__init__(message)
