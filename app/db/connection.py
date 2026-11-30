import os
from collections.abc import AsyncGenerator
from functools import lru_cache

from dotenv import load_dotenv
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

load_dotenv()


@lru_cache(maxsize=1)
def get_engine() -> AsyncEngine:
    """Create and return the asynchronous database engine."""

    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        raise RuntimeError(
            "DATABASE_URL environment variable is not configured."
        )

    return create_async_engine(
        database_url,
        pool_pre_ping=True,
    )


@lru_cache(maxsize=1)
def get_session_factory() -> async_sessionmaker[AsyncSession]:
    """Create and return the asynchronous session factory."""

    return async_sessionmaker(
        bind=get_engine(),
        class_=AsyncSession,
        expire_on_commit=False,
    )


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Provide a database session for FastAPI dependencies."""

    async with get_session_factory()() as session:
        yield session


async def dispose_engine() -> None:
    """Dispose database connections and clear cached instances."""

    if get_engine.cache_info().currsize:
        await get_engine().dispose()

    get_session_factory.cache_clear()
    get_engine.cache_clear()
