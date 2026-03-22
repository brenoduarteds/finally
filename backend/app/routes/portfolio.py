"""Portfolio and trade endpoints."""

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel

from app.db import get_db, get_snapshots
from app.services.portfolio import execute_trade, get_portfolio

router = APIRouter(prefix="/api/portfolio", tags=["portfolio"])


class TradeRequest(BaseModel):
    ticker: str
    quantity: float
    side: str  # "buy" or "sell"


@router.get("")
async def portfolio_summary(request: Request):
    """Get current portfolio with live prices."""
    price_cache = request.app.state.price_cache
    return await get_portfolio(price_cache)


@router.post("/trade")
async def trade(request: Request, body: TradeRequest):
    """Execute a buy or sell trade."""
    price_cache = request.app.state.price_cache
    source = request.app.state.market_source

    result = await execute_trade(
        ticker=body.ticker,
        quantity=body.quantity,
        side=body.side,
        price_cache=price_cache,
    )

    if not result["success"]:
        raise HTTPException(status_code=400, detail=result["error"])

    # If a new ticker was added to watchlist, also add to market data source
    if body.ticker.upper() not in source.get_tickers():
        await source.add_ticker(body.ticker.upper())

    return result


@router.get("/history")
async def portfolio_history(limit: int = 500):
    """Get portfolio value history."""
    db = await get_db()
    try:
        snapshots = await get_snapshots(db, limit=limit)
        return {"snapshots": snapshots}
    finally:
        await db.close()
