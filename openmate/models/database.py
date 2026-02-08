"""Database setup and session management."""

from contextlib import asynccontextmanager
from pathlib import Path
from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

# Global engine and session maker
_engine: AsyncEngine | None = None
_async_session_maker: async_sessionmaker[AsyncSession] | None = None


class Base(DeclarativeBase):
    """Base class for all models."""

    pass


def get_engine() -> AsyncEngine:
    """
    Get the database engine.

    Returns:
        AsyncEngine instance

    Raises:
        RuntimeError: If database has not been initialized
    """
    global _engine
    if _engine is None:
        raise RuntimeError("Database not initialized. Call init_db() first.")
    return _engine


@asynccontextmanager
async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """
    Get a database session.

    Yields:
        AsyncSession instance

    Example:
        async with get_session() as session:
            result = await session.execute(select(Task))
    """
    global _async_session_maker
    if _async_session_maker is None:
        raise RuntimeError("Database not initialized. Call init_db() first.")

    async with _async_session_maker() as session:
        yield session


async def init_db(
    database_url: str = "sqlite+aiosqlite:///data/openmate.db",
    echo: bool = False,
) -> None:
    """
    Initialize the database.

    Creates engine, session maker, and all tables.

    Args:
        database_url: Database connection URL
        echo: Whether to echo SQL statements
    """
    global _engine, _async_session_maker

    # Create engine
    _engine = create_async_engine(
        database_url,
        echo=echo,
        pool_size=5,
        max_overflow=10,
        pool_pre_ping=True,
        pool_recycle=3600,
    )

    # Create session maker
    _async_session_maker = async_sessionmaker(
        _engine, class_=AsyncSession, expire_on_commit=False
    )

    # Create all tables
    async with _engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    # Ensure data directory exists
    if database_url.startswith("sqlite"):
        db_path = database_url.split("///")[-1]
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)


async def close_db() -> None:
    """Close the database connection."""
    global _engine, _async_session_maker

    if _engine:
        await _engine.dispose()
        _engine = None
        _async_session_maker = None


async def drop_all() -> None:
    """Drop all tables (use with caution)."""
    engine = get_engine()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


# Note: Models are automatically registered with Base when imported.
# Import models in main.py or before calling init_db() to ensure tables are created.
__all__ = [
    "Base",
    "get_engine",
    "get_session",
    "init_db",
    "close_db",
    "drop_all",
]
