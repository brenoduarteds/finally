"""Tests for repository functions."""

import json

import aiosqlite
import pytest

from app.db import repositories as repo
from app.db.schema import create_tables
from app.db.seed import seed_data


@pytest.fixture
async def db():
    conn = await aiosqlite.connect(":memory:")
    conn.row_factory = aiosqlite.Row
    await create_tables(conn)
    await seed_data(conn)
    yield conn
    await conn.close()


# --- User Profile ---


class TestUserProfile:
    async def test_get_default_user(self, db):
        profile = await repo.get_user_profile(db)
        assert profile["id"] == "default"
        assert profile["cash_balance"] == 10000.0

    async def test_get_nonexistent_user(self, db):
        profile = await repo.get_user_profile(db, user_id="nobody")
        assert profile == {}

    async def test_update_cash_balance(self, db):
        await repo.update_cash_balance(db, "default", 5000.0)
        profile = await repo.get_user_profile(db)
        assert profile["cash_balance"] == 5000.0


# --- Watchlist ---


class TestWatchlist:
    async def test_get_watchlist(self, db):
        tickers = await repo.get_watchlist(db)
        assert len(tickers) == 10
        assert "AAPL" in tickers

    async def test_add_to_watchlist(self, db):
        result = await repo.add_to_watchlist(db, "default", "PYPL")
        assert result is True
        tickers = await repo.get_watchlist(db)
        assert "PYPL" in tickers

    async def test_add_duplicate_returns_false(self, db):
        result = await repo.add_to_watchlist(db, "default", "AAPL")
        assert result is False

    async def test_remove_from_watchlist(self, db):
        result = await repo.remove_from_watchlist(db, "default", "AAPL")
        assert result is True
        tickers = await repo.get_watchlist(db)
        assert "AAPL" not in tickers

    async def test_remove_nonexistent_returns_false(self, db):
        result = await repo.remove_from_watchlist(db, "default", "ZZZZ")
        assert result is False

    async def test_add_normalizes_case(self, db):
        await repo.add_to_watchlist(db, "default", "pypl")
        tickers = await repo.get_watchlist(db)
        assert "PYPL" in tickers


# --- Positions ---


class TestPositions:
    async def test_no_positions_initially(self, db):
        positions = await repo.get_positions(db)
        assert positions == []

    async def test_upsert_creates_position(self, db):
        await repo.upsert_position(db, "default", "AAPL", 10, 150.0)
        pos = await repo.get_position(db, "default", "AAPL")
        assert pos is not None
        assert pos["quantity"] == 10
        assert pos["avg_cost"] == 150.0

    async def test_upsert_updates_existing(self, db):
        await repo.upsert_position(db, "default", "AAPL", 10, 150.0)
        await repo.upsert_position(db, "default", "AAPL", 20, 155.0)
        pos = await repo.get_position(db, "default", "AAPL")
        assert pos["quantity"] == 20
        assert pos["avg_cost"] == 155.0

    async def test_get_position_nonexistent(self, db):
        pos = await repo.get_position(db, "default", "ZZZZ")
        assert pos is None

    async def test_delete_position(self, db):
        await repo.upsert_position(db, "default", "AAPL", 10, 150.0)
        await repo.delete_position(db, "default", "AAPL")
        pos = await repo.get_position(db, "default", "AAPL")
        assert pos is None

    async def test_get_positions_sorted(self, db):
        await repo.upsert_position(db, "default", "TSLA", 5, 200.0)
        await repo.upsert_position(db, "default", "AAPL", 10, 150.0)
        positions = await repo.get_positions(db)
        tickers = [p["ticker"] for p in positions]
        assert tickers == ["AAPL", "TSLA"]

    async def test_position_ticker_normalized(self, db):
        await repo.upsert_position(db, "default", "aapl", 10, 150.0)
        pos = await repo.get_position(db, "default", "AAPL")
        assert pos is not None
        assert pos["ticker"] == "AAPL"


# --- Trades ---


class TestTrades:
    async def test_record_trade(self, db):
        trade = await repo.record_trade(db, "default", "AAPL", "buy", 10, 150.0)
        assert trade["ticker"] == "AAPL"
        assert trade["side"] == "buy"
        assert trade["quantity"] == 10
        assert trade["price"] == 150.0
        assert trade["id"] is not None
        assert trade["executed_at"] is not None

    async def test_get_trades(self, db):
        await repo.record_trade(db, "default", "AAPL", "buy", 10, 150.0)
        await repo.record_trade(db, "default", "GOOGL", "buy", 5, 170.0)
        trades = await repo.get_trades(db)
        assert len(trades) == 2
        # Newest first
        assert trades[0]["ticker"] == "GOOGL"

    async def test_get_trades_limit(self, db):
        for i in range(5):
            await repo.record_trade(db, "default", "AAPL", "buy", 1, 150.0 + i)
        trades = await repo.get_trades(db, limit=3)
        assert len(trades) == 3

    async def test_no_trades_initially(self, db):
        trades = await repo.get_trades(db)
        assert trades == []


# --- Portfolio Snapshots ---


class TestSnapshots:
    async def test_record_and_get_snapshot(self, db):
        await repo.record_snapshot(db, "default", 10500.0)
        snapshots = await repo.get_snapshots(db)
        assert len(snapshots) == 1
        assert snapshots[0]["total_value"] == 10500.0

    async def test_snapshots_newest_first(self, db):
        await repo.record_snapshot(db, "default", 10000.0)
        await repo.record_snapshot(db, "default", 10500.0)
        snapshots = await repo.get_snapshots(db)
        assert snapshots[0]["total_value"] == 10500.0

    async def test_snapshots_limit(self, db):
        for i in range(10):
            await repo.record_snapshot(db, "default", 10000.0 + i * 100)
        snapshots = await repo.get_snapshots(db, limit=5)
        assert len(snapshots) == 5


# --- Chat Messages ---


class TestChatMessages:
    async def test_save_and_get_message(self, db):
        msg = await repo.save_chat_message(db, "default", "user", "Hello")
        assert msg["role"] == "user"
        assert msg["content"] == "Hello"
        assert msg["actions"] is None

        history = await repo.get_chat_history(db)
        assert len(history) == 1
        assert history[0]["content"] == "Hello"

    async def test_message_with_actions(self, db):
        actions = json.dumps([{"type": "trade", "ticker": "AAPL", "side": "buy"}])
        msg = await repo.save_chat_message(db, "default", "assistant", "Done!", actions)
        assert msg["actions"] == actions

    async def test_chat_history_chronological(self, db):
        await repo.save_chat_message(db, "default", "user", "First")
        await repo.save_chat_message(db, "default", "assistant", "Second")
        await repo.save_chat_message(db, "default", "user", "Third")
        history = await repo.get_chat_history(db)
        assert [m["content"] for m in history] == ["First", "Second", "Third"]

    async def test_chat_history_limit(self, db):
        for i in range(10):
            await repo.save_chat_message(db, "default", "user", f"Message {i}")
        history = await repo.get_chat_history(db, limit=5)
        assert len(history) == 5
        # Should get the 5 most recent, in chronological order
        assert history[0]["content"] == "Message 5"
        assert history[-1]["content"] == "Message 9"

    async def test_no_history_initially(self, db):
        history = await repo.get_chat_history(db)
        assert history == []
