import os

import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import create_async_engine

import app.db.session as session_mod
import app.models  # noqa: F401
from app.core.config import settings
from app.db.base import Base

TEST_DB = os.environ.get("TEST_DATABASE_URL", "postgresql://intizomly:intizomly@localhost:5432/intizomly_test")
TOKEN = "123456:TEST"


@pytest_asyncio.fixture
async def db(monkeypatch):
    monkeypatch.setattr(settings, "database_url", TEST_DB)
    monkeypatch.setattr(settings, "bot_token", TOKEN)
    monkeypatch.setattr(settings, "allowed_telegram_ids", "")
    session_mod._maker = None
    engine = create_async_engine(settings.db_url)
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.drop_all)
            await conn.run_sync(Base.metadata.create_all)
    except Exception as e:  # no database available
        pytest.skip(f"PostgreSQL not available: {e}")
    yield
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()
    session_mod._maker = None
