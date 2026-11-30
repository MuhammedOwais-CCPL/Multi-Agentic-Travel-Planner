"""Alembic migration environment (async).

Purpose:
    Run schema migrations against the configured PostgreSQL database using the
    application's async engine and settings.

How it works:
    - The database URL is taken from application settings (DATABASE_URL),
      keeping secrets out of version control.
    - ``target_metadata`` points at the shared declarative ``Base.metadata``.
      As models are added in later sprints (and imported here), Alembic's
      autogenerate will detect them.

Sprint 1.1 note:
    No models exist yet, so autogenerate would produce empty migrations. The
    tooling is configured and ready.
"""

import asyncio
from logging.config import fileConfig

# Importing the models package registers every model on Base.metadata so that
# Alembic autogenerate can detect them.
import app.models  # noqa: E402, F401
from alembic import context
from app.core.config import get_settings
from app.db.base import Base
from sqlalchemy.ext.asyncio import async_engine_from_config
from sqlalchemy.pool import NullPool

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Inject the runtime database URL from settings.
settings = get_settings()
if settings.database_url:
    config.set_main_option("sqlalchemy.url", settings.database_url)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode (emit SQL without a DBAPI connection)."""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection) -> None:  # type: ignore[no-untyped-def]
    """Configure context with a live connection and run migrations."""
    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()


async def run_migrations_online() -> None:
    """Run migrations in 'online' mode using the async engine."""
    connectable = async_engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=NullPool,
    )
    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)
    await connectable.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    asyncio.run(run_migrations_online())
