"""Security-config guards: production must refuse a weak JWT secret."""

import pytest
from app.core.config.settings import Environment, Settings
from pydantic import ValidationError

_STRONG = "s3cure-" + "x" * 40  # 40+ chars, no "dev"/"change-me"


def test_production_rejects_default_weak_secret() -> None:
    with pytest.raises(ValidationError):
        Settings(environment=Environment.PRODUCTION, jwt_secret="dev-insecure-change-me")


def test_production_rejects_short_secret() -> None:
    with pytest.raises(ValidationError):
        Settings(environment=Environment.PRODUCTION, jwt_secret="short-but-no-banned-word")


def test_production_accepts_strong_secret() -> None:
    s = Settings(environment=Environment.PRODUCTION, jwt_secret=_STRONG)
    assert s.is_production and s.jwt_secret == _STRONG


def test_development_allows_weak_secret() -> None:
    # The guard must never fire outside production (dev/test convenience).
    s = Settings(environment=Environment.DEVELOPMENT, jwt_secret="dev-insecure-change-me")
    assert not s.is_production
