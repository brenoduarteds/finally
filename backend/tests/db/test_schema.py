"""Tests for schema creation."""

import aiosqlite
import pytest

from app.db.schema import create_tables

EXPECTED_TABLES = [
    "users_profile",
    "watchlist",
    "positions",
    "trades",
    "portfolio_snapshots",
    "chat_messages",
]


@pytest.fixture
async def db():
    conn = await aiosqlite.connect(":memory:")
    conn.row_factory = aiosqlite.Row
    yield conn
    await conn.close()


async def test_create_tables(db):
    """All tables should be created."""
    await create_tables(db)
    rows = await db.execute_fetchall(
        "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
    )
    table_names = [row[0] for row in rows]
    for table in EXPECTED_TABLES:
        assert table in table_names


async def test_create_tables_idempotent(db):
    """Calling create_tables twice should not error."""
    await create_tables(db)
    await create_tables(db)
    rows = await db.execute_fetchall(
        "SELECT name FROM sqlite_master WHERE type='table'"
    )
    table_names = [row[0] for row in rows]
    for table in EXPECTED_TABLES:
        assert table in table_names


async def test_trades_side_constraint(db):
    """Trades side column only allows 'buy' or 'sell'."""
    await create_tables(db)
    with pytest.raises(aiosqlite.IntegrityError):
        await db.execute(
            "INSERT INTO trades (id, user_id, ticker, side, quantity, price, executed_at) "
            "VALUES ('t1', 'default', 'AAPL', 'hold', 1, 100, '2024-01-01')"
        )


async def test_chat_messages_role_constraint(db):
    """Chat messages role column only allows 'user' or 'assistant'."""
    await create_tables(db)
    with pytest.raises(aiosqlite.IntegrityError):
        await db.execute(
            "INSERT INTO chat_messages (id, user_id, role, content, created_at) "
            "VALUES ('m1', 'default', 'system', 'hello', '2024-01-01')"
        )


async def test_watchlist_unique_constraint(db):
    """Cannot add duplicate user_id+ticker to watchlist."""
    await create_tables(db)
    await db.execute(
        "INSERT INTO watchlist (id, user_id, ticker, added_at) "
        "VALUES ('w1', 'default', 'AAPL', '2024-01-01')"
    )
    with pytest.raises(aiosqlite.IntegrityError):
        await db.execute(
            "INSERT INTO watchlist (id, user_id, ticker, added_at) "
            "VALUES ('w2', 'default', 'AAPL', '2024-01-01')"
        )


async def test_positions_unique_constraint(db):
    """Cannot add duplicate user_id+ticker to positions."""
    await create_tables(db)
    await db.execute(
        "INSERT INTO positions (id, user_id, ticker, quantity, avg_cost, updated_at) "
        "VALUES ('p1', 'default', 'AAPL', 10, 150, '2024-01-01')"
    )
    with pytest.raises(aiosqlite.IntegrityError):
        await db.execute(
            "INSERT INTO positions (id, user_id, ticker, quantity, avg_cost, updated_at) "
            "VALUES ('p2', 'default', 'AAPL', 5, 160, '2024-01-01')"
        )
