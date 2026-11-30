"""Abstract base service.

The service layer holds business logic and orchestrates repositories and other
services. It depends on abstractions (repositories) rather than the database
directly. This base is intentionally thin for now; shared concerns (transaction
helpers, etc.) will be added as concrete services appear.
"""


class BaseService:
    """Marker base class for application services.

    Concrete services receive their dependencies (repositories, other services)
    via the constructor and are provided to routes through dependency injection.
    """
