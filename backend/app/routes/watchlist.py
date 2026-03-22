"""Watchlist endpoints."""

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel

from app.db import add_to_watchlist, get_db, get_watchlist, remove_from_watchlist

router = APIRouter(prefix="/api/watchlist", tags=["watchlist"])


class WatchlistAddRequest(BaseModel):
    ticker: str


@router.get("")
async def list_watchlist(request: Request):
    """Get watchlist with live price data."""
    price_cache = request.app.state.price_cache
    db = await get_db()
    try:
        tickers = await get_watchlist(db)
        items = []
        for ticker in tickers:
            update = price_cache.get(ticker)
            if update:
                items.append(update.to_dict())
            else:
                items.append({
                    "ticker": ticker,
                    "price": None,
                    "previous_price": None,
                    "change": None,
                    "change_percent": None,
                    "direction": "flat",
                })
        return {"watchlist": items}
    finally:
        await db.close()


@router.post("")
async def add_ticker(request: Request, body: WatchlistAddRequest):
    """Add a ticker to the watchlist."""
    ticker = body.ticker.upper()
    source = request.app.state.market_source

    db = await get_db()
    try:
        added = await add_to_watchlist(db, "default", ticker)
    finally:
        await db.close()

    if added:
        await source.add_ticker(ticker)
        return {"status": "success", "ticker": ticker}
    return {"status": "already_exists", "ticker": ticker}


@router.delete("/{ticker}")
async def remove_ticker(request: Request, ticker: str):
    """Remove a ticker from the watchlist."""
    ticker = ticker.upper()
    source = request.app.state.market_source

    db = await get_db()
    try:
        removed = await remove_from_watchlist(db, "default", ticker)
    finally:
        await db.close()

    if removed:
        await source.remove_ticker(ticker)
        return {"status": "success", "ticker": ticker}
    raise HTTPException(status_code=404, detail=f"{ticker} not found in watchlist")
