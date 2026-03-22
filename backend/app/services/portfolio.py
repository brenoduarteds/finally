"""Portfolio trade execution service.

Reusable by both REST endpoints and LLM chat auto-execution.
"""

from app.db import (
    add_to_watchlist,
    delete_position,
    get_db,
    get_position,
    get_positions,
    get_user_profile,
    get_watchlist,
    record_snapshot,
    record_trade,
    update_cash_balance,
    upsert_position,
)
from app.market import PriceCache


async def execute_trade(
    ticker: str,
    quantity: float,
    side: str,
    price_cache: PriceCache,
    user_id: str = "default",
) -> dict:
    """Execute a trade with full validation.

    Returns {"success": True, "trade": {...}, "portfolio": {...}}
    or {"success": False, "error": "..."}.
    """
    ticker = ticker.upper()

    # Validate inputs
    if side not in ("buy", "sell"):
        return {"success": False, "error": "Side must be 'buy' or 'sell'"}

    if quantity <= 0:
        return {"success": False, "error": "Quantity must be greater than 0"}

    # Get current price
    current_price = price_cache.get_price(ticker)
    if current_price is None:
        return {"success": False, "error": f"No price available for {ticker}"}

    db = await get_db()
    try:
        profile = await get_user_profile(db, user_id)
        cash = profile["cash_balance"]

        if side == "buy":
            cost = quantity * current_price
            if cost > cash:
                return {"success": False, "error": "Insufficient cash"}

            # Update cash
            new_cash = cash - cost
            await update_cash_balance(db, user_id, new_cash)

            # Update position (calculate new avg_cost)
            existing = await get_position(db, user_id, ticker)
            if existing:
                old_qty = existing["quantity"]
                old_avg = existing["avg_cost"]
                new_qty = old_qty + quantity
                new_avg = (old_qty * old_avg + quantity * current_price) / new_qty
            else:
                new_qty = quantity
                new_avg = current_price
            await upsert_position(db, user_id, ticker, new_qty, new_avg)

        else:  # sell
            existing = await get_position(db, user_id, ticker)
            if not existing or existing["quantity"] < quantity:
                return {"success": False, "error": "Insufficient shares"}

            proceeds = quantity * current_price
            new_cash = cash + proceeds
            await update_cash_balance(db, user_id, new_cash)

            new_qty = existing["quantity"] - quantity
            if new_qty < 1e-9:  # effectively zero
                await delete_position(db, user_id, ticker)
            else:
                await upsert_position(db, user_id, ticker, new_qty, existing["avg_cost"])

        # Record the trade
        trade = await record_trade(db, user_id, ticker, side, quantity, current_price)

        # Record portfolio snapshot
        portfolio = await _build_portfolio(db, user_id, price_cache)
        await record_snapshot(db, user_id, portfolio["total_value"])

        # Add to watchlist if not already there
        watchlist = await get_watchlist(db, user_id)
        if ticker not in watchlist:
            await add_to_watchlist(db, user_id, ticker)

        return {"success": True, "trade": trade, "portfolio": portfolio}
    finally:
        await db.close()


async def get_portfolio(price_cache: PriceCache, user_id: str = "default") -> dict:
    """Build full portfolio summary."""
    db = await get_db()
    try:
        return await _build_portfolio(db, user_id, price_cache)
    finally:
        await db.close()


async def _build_portfolio(db, user_id: str, price_cache: PriceCache) -> dict:
    """Build portfolio dict from DB and cache."""
    profile = await get_user_profile(db, user_id)
    cash = profile["cash_balance"]
    positions = await get_positions(db, user_id)

    enriched = []
    positions_value = 0.0

    for pos in positions:
        ticker = pos["ticker"]
        qty = pos["quantity"]
        avg_cost = pos["avg_cost"]
        current_price = price_cache.get_price(ticker) or avg_cost
        market_value = qty * current_price
        cost_basis = qty * avg_cost
        unrealized_pnl = market_value - cost_basis
        pnl_percent = (unrealized_pnl / cost_basis * 100) if cost_basis else 0.0

        positions_value += market_value
        enriched.append({
            "ticker": ticker,
            "quantity": qty,
            "avg_cost": round(avg_cost, 2),
            "current_price": round(current_price, 2),
            "market_value": round(market_value, 2),
            "unrealized_pnl": round(unrealized_pnl, 2),
            "pnl_percent": round(pnl_percent, 2),
            "weight": 0.0,  # calculated below
        })

    total_value = cash + positions_value

    # Calculate weights
    for pos in enriched:
        pos["weight"] = round(pos["market_value"] / total_value * 100, 2) if total_value else 0.0

    return {
        "cash_balance": round(cash, 2),
        "positions": enriched,
        "positions_value": round(positions_value, 2),
        "total_value": round(total_value, 2),
    }
