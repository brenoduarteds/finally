"""Background task for periodic portfolio snapshots."""

import asyncio
import logging

from app.db import get_db, get_positions, get_user_profile, record_snapshot
from app.market import PriceCache

logger = logging.getLogger(__name__)


async def snapshot_loop(price_cache: PriceCache, interval: float = 30.0) -> None:
    """Record portfolio value snapshots every `interval` seconds.

    Runs until cancelled.
    """
    while True:
        try:
            await asyncio.sleep(interval)
            await _take_snapshot(price_cache)
        except asyncio.CancelledError:
            break
        except Exception:
            logger.exception("Error recording portfolio snapshot")


async def _take_snapshot(price_cache: PriceCache, user_id: str = "default") -> None:
    """Calculate total portfolio value and record a snapshot."""
    db = await get_db()
    try:
        profile = await get_user_profile(db, user_id)
        cash = profile.get("cash_balance", 0.0)
        positions = await get_positions(db, user_id)

        positions_value = 0.0
        for pos in positions:
            price = price_cache.get_price(pos["ticker"]) or pos["avg_cost"]
            positions_value += pos["quantity"] * price

        total_value = cash + positions_value
        await record_snapshot(db, user_id, round(total_value, 2))
    finally:
        await db.close()
