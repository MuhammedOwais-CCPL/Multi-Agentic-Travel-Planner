"""Application exception hierarchy.

A small, explicit hierarchy lets the service/repository layers raise meaningful
errors that the centralized handlers translate into standardized HTTP responses.
Raising these instead of ``HTTPException`` keeps business code free of web
framework details.
"""

from app.schemas.response import ErrorItem


# Note: the base class intentionally uses the idiomatic "Exception" suffix while
# concrete subclasses below use the "Error" suffix. N818 is ignored for this file
# in pyproject.toml to allow that convention.
class AppException(Exception):
    """Base class for all expected application errors.

    Attributes:
        status_code: HTTP status to return.
        message: Safe, human-readable message (shown to clients).
        errors: Optional list of granular error details.
    """

    status_code: int = 500
    default_message: str = "An unexpected error occurred."

    def __init__(
        self,
        message: str | None = None,
        *,
        status_code: int | None = None,
        errors: list[ErrorItem] | None = None,
    ) -> None:
        self.message = message or self.default_message
        if status_code is not None:
            self.status_code = status_code
        self.errors = errors
        super().__init__(self.message)


class BadRequestError(AppException):
    status_code = 400
    default_message = "The request was invalid."


class UnauthorizedError(AppException):
    status_code = 401
    default_message = "Authentication is required."


class ForbiddenError(AppException):
    status_code = 403
    default_message = "You do not have permission to perform this action."


class NotFoundError(AppException):
    status_code = 404
    default_message = "The requested resource was not found."


class ConflictError(AppException):
    status_code = 409
    default_message = "The request conflicts with the current state."


class ServiceUnavailableError(AppException):
    status_code = 503
    default_message = "The service is temporarily unavailable."
