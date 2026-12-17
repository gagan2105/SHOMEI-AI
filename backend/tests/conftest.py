"""Pytest configuration for SHOMEI AI backend tests."""

import os
import tempfile
from pathlib import Path
from typing import AsyncGenerator

# Configure test environment BEFORE importing app modules
_TEST_DIR = tempfile.TemporaryDirectory(prefix="shomei_test_")
_TEST_DB_PATH = Path(_TEST_DIR.name) / "test_shomei.db"

os.environ["ENVIRONMENT"] = "test"
os.environ["DEBUG"] = "false"
os.environ["SECRET_KEY"] = "test-secret-key-for-shomei-ai-unit-tests-at-least-32-chars"
os.environ["BCRYPT_ROUNDS"] = "4"  # fast hashing during tests
os.environ["DATABASE_URL"] = f"sqlite+aiosqlite:///{_TEST_DB_PATH.as_posix()}"
os.environ["DATABASE_URL_SYNC"] = f"sqlite:///{_TEST_DB_PATH.as_posix()}"

import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
get_settings.cache_clear()

from app.core.database import Base, async_session_maker, engine
import app.models  # noqa: F401
from app.main import app


@pytest_asyncio.fixture(autouse=True)
async def reset_database() -> AsyncGenerator[None, None]:
    """Create a fresh schema before each test and drop it afterward."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    """Provide an async database session for direct assertions."""
    async with async_session_maker() as session:
        yield session


@pytest_asyncio.fixture
async def client() -> AsyncGenerator[AsyncClient, None]:
    """Provide an HTTP test client bound directly to the FastAPI app."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
