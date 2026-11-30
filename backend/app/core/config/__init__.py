"""Configuration package.

Re-exports the settings API so callers can use the stable import path
``from app.core.config import get_settings`` regardless of internal layout.
"""

from app.core.config.settings import Environment, Settings, get_settings

__all__ = ["Environment", "Settings", "get_settings"]
