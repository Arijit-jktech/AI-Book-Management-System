"""
Conftest for pytest

Shared fixtures for all tests.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

from app.core.database import Base
from app.core.security import get_password_hash


@pytest.fixture
async def test_db():
    """Create test database session."""
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        echo=False,
        future=True,
    )

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async_session = sessionmaker(
        engine, class_=AsyncSession, expire_on_commit=False, future=True
    )

    async with async_session() as session:
        yield session

    await engine.dispose()


@pytest.fixture
def sample_user_data():
    """Sample user data for tests."""
    return {
        "username": "dummyuser",
        "email": "dummyuser@example.com",
        "full_name": "Dummy User",
        "password": "DummyPassword123",
    }


@pytest.fixture
def sample_book_data():
    """Sample book data for tests."""
    return {
        "title": "Dummy Book",
        "author": "Dummy Author",
        "genre": "Fiction",
        "year_published": 2020,
        "description": "A dummy book",
        "isbn": "123-456-789",
        "pages": 250,
    }