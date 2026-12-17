"""SHOMEI AI - Database Configuration"""

from contextlib import asynccontextmanager
from typing import AsyncGenerator, Dict, Any

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.pool import NullPool

from app.core.config import settings


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy models."""
    pass


def _build_async_engine_kwargs() -> Dict[str, Any]:
    """Build SQLAlchemy async engine arguments safely for both Postgres and SQLite."""
    url = settings.database_url_async
    kwargs: Dict[str, Any] = {"echo": settings.DEBUG}

    if url.startswith("sqlite"):
        kwargs["poolclass"] = NullPool
    elif settings.is_development:
        # NullPool cannot be combined with pool_size/max_overflow in SQLAlchemy 2.0
        kwargs["poolclass"] = NullPool
    else:
        kwargs["pool_size"] = settings.DB_POOL_SIZE
        kwargs["max_overflow"] = settings.DB_MAX_OVERFLOW
        kwargs["pool_pre_ping"] = True

    return kwargs


# Create async engine
engine: AsyncEngine = create_async_engine(
    settings.database_url_async,
    **_build_async_engine_kwargs(),
)

# Create async session factory
async_session_maker = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Dependency for getting async database session."""
    async with async_session_maker() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


@asynccontextmanager
async def get_db_context() -> AsyncGenerator[AsyncSession, None]:
    """Context manager for getting async database session outside of FastAPI."""
    async with async_session_maker() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def init_db() -> None:
    """Initialize database - create all tables."""
    # Ensure all models are imported before creating metadata
    import app.models  # noqa: F401
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def close_db() -> None:
    """Close database connections."""
    await engine.dispose()


def get_sync_engine():
    """Get synchronous engine for Alembic migrations."""
    from sqlalchemy import create_engine
    return create_engine(settings.database_url_sync, echo=settings.DEBUG)
