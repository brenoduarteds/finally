"""Tests for seed data."""

import aiosqlite
import pytest

from app.db.schema import create_tables
from app.db.seed import DEFAULT_TICKERS, seed_data


@pytest.fixture
async def db():
    conn = await aiosqlite.connect(":memory:")
    conn.row_factory = aiosqlite.Row
    await create_tables(conn)
    yield conn
    await conn.close()


async def test_seed_creates_default_user(db):
    """Seed should create the default user with $10,000."""
    await seed_data(db)
    rows = await db.execute_fetchall("SELECT * FROM users_profile WHERE id = 'default'")
    assert len(rows) == 1
    user = dict(rows[0])
    assert user["cash_balance"] == 10000.0
    assert user["created_at"] is not None


async def test_seed_creates_watchlist(db):
    """Seed should create 10 watchlist entries."""
    await seed_data(db)
    rows = await db.execute_fetchall("SELECT ticker FROM watchlist WHERE user_id = 'default'")
    tickers = [row[0] for row in rows]
    assert len(tickers) == 10
    assert set(tickers) == set(DEFAULT_TICKERS)


async def test_seed_is_idempotent(db):
    """Running seed twice should not duplicate data."""
    await seed_data(db)
    await seed_data(db)
    rows = await db.execute_fetchall("SELECT * FROM users_profile WHERE id = 'default'")
    assert len(rows) == 1
    rows = await db.execute_fetchall("SELECT * FROM watchlist WHERE user_id = 'default'")
    assert len(rows) == 10
