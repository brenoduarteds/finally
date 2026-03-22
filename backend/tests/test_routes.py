"""Tests for API routes."""

import os
from contextlib import asynccontextmanager
from unittest.mock import AsyncMock, MagicMock

import pytest
from httpx import ASGITransport, AsyncClient

from app.market import PriceCache


def _make_price_cache() -> PriceCache:
    """Create a PriceCache with known test prices."""
    cache = PriceCache()
    cache.update("AAPL", 150.0)
    cache.update("GOOGL", 2800.0)
    cache.update("MSFT", 300.0)
    cache.update("TSLA", 200.0)
    return cache


def _make_mock_source():
    """Create a mock MarketDataSource."""
    source = MagicMock()
    source.start = AsyncMock()
    source.stop = AsyncMock()
    source.add_ticker = AsyncMock()
    source.remove_ticker = AsyncMock()
    source.get_tickers.return_value = ["AAPL", "GOOGL", "MSFT", "TSLA"]
    return source


@pytest.fixture
async def client(tmp_path):
    """Async test client with temp file DB."""
    # Use a temp file for the DB so all get_db() calls share state
    db_path = str(tmp_path / "test.db")
    os.environ["FINALLY_DB_PATH"] = db_path

    from fastapi import FastAPI
    from fastapi.middleware.cors import CORSMiddleware

    import app.db.connection as conn_mod
    from app.db import get_db
    from app.routes import chat, health, portfolio, watchlist

    # Point connection module to temp DB
    conn_mod._initialized.clear()
    conn_mod.DB_PATH = db_path

    price_cache = _make_price_cache()
    mock_source = _make_mock_source()

    @asynccontextmanager
    async def lifespan(application: FastAPI):
        db = await get_db()
        await db.close()
        application.state.price_cache = price_cache
        application.state.market_source = mock_source
        yield

    test_app = FastAPI(lifespan=lifespan)
    test_app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )
    test_app.include_router(health.router)
    test_app.include_router(portfolio.router)
    test_app.include_router(watchlist.router)
    test_app.include_router(chat.router)

    # Set state directly (ASGITransport doesn't run lifespan)
    test_app.state.price_cache = price_cache
    test_app.state.market_source = mock_source

    # Initialize DB
    db = await get_db()
    await db.close()

    transport = ASGITransport(app=test_app, raise_app_exceptions=False)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac

    # Cleanup
    conn_mod._initialized.clear()


# --- Health ---


@pytest.mark.asyncio
async def test_health(client):
    resp = await client.get("/api/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert data["version"] == "0.1.0"


# --- Portfolio ---


@pytest.mark.asyncio
async def test_portfolio_initial(client):
    resp = await client.get("/api/portfolio")
    assert resp.status_code == 200
    data = resp.json()
    assert data["cash_balance"] == 10000.0
    assert data["positions"] == []
    assert data["total_value"] == 10000.0


@pytest.mark.asyncio
async def test_buy_trade(client):
    resp = await client.post(
        "/api/portfolio/trade",
        json={"ticker": "AAPL", "quantity": 10, "side": "buy"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["success"] is True
    assert data["trade"]["ticker"] == "AAPL"
    assert data["trade"]["quantity"] == 10
    assert data["trade"]["price"] == 150.0

    portfolio = data["portfolio"]
    assert portfolio["cash_balance"] == 10000.0 - 10 * 150.0
    assert len(portfolio["positions"]) == 1
    assert portfolio["positions"][0]["ticker"] == "AAPL"
    assert portfolio["positions"][0]["quantity"] == 10


@pytest.mark.asyncio
async def test_sell_trade(client):
    # Buy first
    await client.post(
        "/api/portfolio/trade",
        json={"ticker": "AAPL", "quantity": 10, "side": "buy"},
    )
    # Sell some
    resp = await client.post(
        "/api/portfolio/trade",
        json={"ticker": "AAPL", "quantity": 5, "side": "sell"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["success"] is True
    portfolio = data["portfolio"]
    assert portfolio["positions"][0]["quantity"] == 5
    assert portfolio["cash_balance"] == 10000.0 - 1500.0 + 750.0


@pytest.mark.asyncio
async def test_trade_insufficient_cash(client):
    resp = await client.post(
        "/api/portfolio/trade",
        json={"ticker": "GOOGL", "quantity": 100, "side": "buy"},
    )
    assert resp.status_code == 400
    assert "Insufficient cash" in resp.json()["detail"]


@pytest.mark.asyncio
async def test_trade_insufficient_shares(client):
    resp = await client.post(
        "/api/portfolio/trade",
        json={"ticker": "AAPL", "quantity": 5, "side": "sell"},
    )
    assert resp.status_code == 400
    assert "Insufficient shares" in resp.json()["detail"]


@pytest.mark.asyncio
async def test_trade_negative_quantity(client):
    resp = await client.post(
        "/api/portfolio/trade",
        json={"ticker": "AAPL", "quantity": -1, "side": "buy"},
    )
    assert resp.status_code == 400
    assert "Quantity must be greater than 0" in resp.json()["detail"]


@pytest.mark.asyncio
async def test_trade_no_price(client):
    resp = await client.post(
        "/api/portfolio/trade",
        json={"ticker": "UNKNOWN", "quantity": 1, "side": "buy"},
    )
    assert resp.status_code == 400
    assert "No price available" in resp.json()["detail"]


# --- Watchlist ---


@pytest.mark.asyncio
async def test_watchlist_initial(client):
    resp = await client.get("/api/watchlist")
    assert resp.status_code == 200
    data = resp.json()
    tickers = [item["ticker"] for item in data["watchlist"]]
    assert "AAPL" in tickers
    assert "GOOGL" in tickers


@pytest.mark.asyncio
async def test_watchlist_add(client):
    resp = await client.post("/api/watchlist", json={"ticker": "XYZ"})
    assert resp.status_code == 200
    assert resp.json()["status"] == "success"

    # Adding again should return already_exists
    resp = await client.post("/api/watchlist", json={"ticker": "XYZ"})
    assert resp.json()["status"] == "already_exists"


@pytest.mark.asyncio
async def test_watchlist_remove(client):
    resp = await client.delete("/api/watchlist/AAPL")
    assert resp.status_code == 200
    assert resp.json()["status"] == "success"


@pytest.mark.asyncio
async def test_watchlist_remove_not_found(client):
    resp = await client.delete("/api/watchlist/DOESNOTEXIST")
    assert resp.status_code == 404


# --- Chat ---


@pytest.mark.asyncio
async def test_chat_stub(client, monkeypatch):
    monkeypatch.setenv("LLM_MOCK", "true")
    resp = await client.post("/api/chat", json={"message": "hello"})
    assert resp.status_code == 200
    data = resp.json()
    assert "hello" in data["message"]
    assert data["trades"] == []
    assert data["watchlist_changes"] == []


# --- Portfolio History ---


@pytest.mark.asyncio
async def test_portfolio_history_empty(client):
    """History is empty before any trades or snapshots."""
    resp = await client.get("/api/portfolio/history")
    assert resp.status_code == 200
    data = resp.json()
    assert "snapshots" in data
    assert isinstance(data["snapshots"], list)


@pytest.mark.asyncio
async def test_portfolio_history_after_trade(client):
    """A snapshot is recorded after each trade."""
    await client.post(
        "/api/portfolio/trade",
        json={"ticker": "AAPL", "quantity": 5, "side": "buy"},
    )
    resp = await client.get("/api/portfolio/history")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["snapshots"]) >= 1
    # Snapshot should have total_value and recorded_at
    snap = data["snapshots"][0]
    assert "total_value" in snap
    assert "recorded_at" in snap


# --- Chat with buy/sell (mock mode) ---


@pytest.mark.asyncio
async def test_chat_buy_executes_trade(client, monkeypatch):
    """Mock mode 'buy' keyword triggers a trade execution."""
    monkeypatch.setenv("LLM_MOCK", "true")
    resp = await client.post("/api/chat", json={"message": "buy some AAPL"})
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["trades"]) == 1
    assert data["trades"][0]["ticker"] == "AAPL"
    assert data["trades"][0]["side"] == "buy"

    # Verify portfolio reflects the purchase
    resp = await client.get("/api/portfolio")
    portfolio = resp.json()
    assert portfolio["cash_balance"] < 10000.0
    assert len(portfolio["positions"]) == 1


@pytest.mark.asyncio
async def test_chat_sell_without_position(client, monkeypatch):
    """Mock mode 'sell' with no position should report error in message."""
    monkeypatch.setenv("LLM_MOCK", "true")
    resp = await client.post("/api/chat", json={"message": "sell AAPL"})
    assert resp.status_code == 200
    data = resp.json()
    # Trade should fail (no position), so trades list should be empty
    assert data["trades"] == []
    # Error should be mentioned in the message
    assert "could not be executed" in data["message"]


@pytest.mark.asyncio
async def test_chat_watchlist_add(client, monkeypatch):
    """Mock mode 'add' keyword triggers a watchlist change."""
    monkeypatch.setenv("LLM_MOCK", "true")
    resp = await client.post("/api/chat", json={"message": "add PYPL to watchlist"})
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["watchlist_changes"]) == 1
    assert data["watchlist_changes"][0]["ticker"] == "PYPL"
    assert data["watchlist_changes"][0]["action"] == "add"


# --- Multiple Sequential Trades ---


@pytest.mark.asyncio
async def test_multiple_buys_same_ticker(client):
    """Buying same ticker twice updates avg cost and quantity."""
    await client.post(
        "/api/portfolio/trade",
        json={"ticker": "AAPL", "quantity": 5, "side": "buy"},
    )
    resp = await client.post(
        "/api/portfolio/trade",
        json={"ticker": "AAPL", "quantity": 3, "side": "buy"},
    )
    assert resp.status_code == 200
    portfolio = resp.json()["portfolio"]
    pos = portfolio["positions"][0]
    assert pos["ticker"] == "AAPL"
    assert pos["quantity"] == 8
    # Both buys at same price (150.0), so avg_cost should be 150.0
    assert pos["avg_cost"] == 150.0
    # Cash should be 10000 - (5+3)*150 = 8800
    assert portfolio["cash_balance"] == 10000.0 - 8 * 150.0


@pytest.mark.asyncio
async def test_buy_different_tickers(client):
    """Buying multiple tickers creates separate positions."""
    await client.post(
        "/api/portfolio/trade",
        json={"ticker": "AAPL", "quantity": 5, "side": "buy"},
    )
    resp = await client.post(
        "/api/portfolio/trade",
        json={"ticker": "MSFT", "quantity": 3, "side": "buy"},
    )
    assert resp.status_code == 200
    portfolio = resp.json()["portfolio"]
    assert len(portfolio["positions"]) == 2
    tickers = {p["ticker"] for p in portfolio["positions"]}
    assert tickers == {"AAPL", "MSFT"}


@pytest.mark.asyncio
async def test_sell_all_removes_position(client):
    """Selling entire position removes it from portfolio."""
    await client.post(
        "/api/portfolio/trade",
        json={"ticker": "AAPL", "quantity": 10, "side": "buy"},
    )
    resp = await client.post(
        "/api/portfolio/trade",
        json={"ticker": "AAPL", "quantity": 10, "side": "sell"},
    )
    assert resp.status_code == 200
    portfolio = resp.json()["portfolio"]
    assert portfolio["positions"] == []
    # Cash should be back to 10000 (buy and sell at same price)
    assert portfolio["cash_balance"] == 10000.0


@pytest.mark.asyncio
async def test_trade_invalid_side(client):
    """Invalid side returns 400."""
    resp = await client.post(
        "/api/portfolio/trade",
        json={"ticker": "AAPL", "quantity": 1, "side": "short"},
    )
    assert resp.status_code == 400
    assert "buy" in resp.json()["detail"].lower() or "sell" in resp.json()["detail"].lower()
