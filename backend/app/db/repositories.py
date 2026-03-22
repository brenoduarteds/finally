"""Data access functions for all database tables."""

from datetime import UTC, datetime
from uuid import uuid4

import aiosqlite


def _now() -> str:
    return datetime.now(UTC).isoformat()


def _row_to_dict(row: aiosqlite.Row) -> dict:
    return dict(row)


# --- User Profile ---


async def get_user_profile(db: aiosqlite.Connection, user_id: str = "default") -> dict:
    """Get user profile by id."""
    async with db.execute(
        "SELECT * FROM users_profile WHERE id = ?", (user_id,)
    ) as cursor:
        row = await cursor.fetchone()
        return _row_to_dict(row) if row else {}


async def update_cash_balance(
    db: aiosqlite.Connection, user_id: str, new_balance: float
) -> None:
    """Update user's cash balance."""
    await db.execute(
        "UPDATE users_profile SET cash_balance = ? WHERE id = ?",
        (new_balance, user_id),
    )
    await db.commit()


# --- Watchlist ---


async def get_watchlist(db: aiosqlite.Connection, user_id: str = "default") -> list[str]:
    """Get list of ticker strings for user's watchlist."""
    rows = await db.execute_fetchall(
        "SELECT ticker FROM watchlist WHERE user_id = ? ORDER BY added_at",
        (user_id,),
    )
    return [row[0] for row in rows]


async def add_to_watchlist(
    db: aiosqlite.Connection, user_id: str, ticker: str
) -> bool:
    """Add ticker to watchlist. Returns False if already exists."""
    try:
        await db.execute(
            "INSERT INTO watchlist (id, user_id, ticker, added_at) VALUES (?, ?, ?, ?)",
            (str(uuid4()), user_id, ticker.upper(), _now()),
        )
        await db.commit()
        return True
    except aiosqlite.IntegrityError:
        return False


async def remove_from_watchlist(
    db: aiosqlite.Connection, user_id: str, ticker: str
) -> bool:
    """Remove ticker from watchlist. Returns False if not found."""
    cursor = await db.execute(
        "DELETE FROM watchlist WHERE user_id = ? AND ticker = ?",
        (user_id, ticker.upper()),
    )
    await db.commit()
    return cursor.rowcount > 0


# --- Positions ---


async def get_positions(db: aiosqlite.Connection, user_id: str = "default") -> list[dict]:
    """Get all positions for a user."""
    rows = await db.execute_fetchall(
        "SELECT * FROM positions WHERE user_id = ? ORDER BY ticker",
        (user_id,),
    )
    return [dict(row) for row in rows]


async def get_position(
    db: aiosqlite.Connection, user_id: str, ticker: str
) -> dict | None:
    """Get a single position or None."""
    async with db.execute(
        "SELECT * FROM positions WHERE user_id = ? AND ticker = ?",
        (user_id, ticker.upper()),
    ) as cursor:
        row = await cursor.fetchone()
        return dict(row) if row else None


async def upsert_position(
    db: aiosqlite.Connection, user_id: str, ticker: str, quantity: float, avg_cost: float
) -> None:
    """Insert or update a position."""
    now = _now()
    await db.execute(
        """INSERT INTO positions (id, user_id, ticker, quantity, avg_cost, updated_at)
           VALUES (?, ?, ?, ?, ?, ?)
           ON CONFLICT(user_id, ticker)
           DO UPDATE SET quantity = ?, avg_cost = ?, updated_at = ?""",
        (str(uuid4()), user_id, ticker.upper(), quantity, avg_cost, now,
         quantity, avg_cost, now),
    )
    await db.commit()


async def delete_position(
    db: aiosqlite.Connection, user_id: str, ticker: str
) -> None:
    """Delete a position."""
    await db.execute(
        "DELETE FROM positions WHERE user_id = ? AND ticker = ?",
        (user_id, ticker.upper()),
    )
    await db.commit()


# --- Trades ---


async def record_trade(
    db: aiosqlite.Connection, user_id: str, ticker: str, side: str, quantity: float, price: float
) -> dict:
    """Record a trade and return the trade dict."""
    trade_id = str(uuid4())
    now = _now()
    await db.execute(
        "INSERT INTO trades (id, user_id, ticker, side, quantity, price, executed_at) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)",
        (trade_id, user_id, ticker.upper(), side, quantity, price, now),
    )
    await db.commit()
    return {
        "id": trade_id,
        "user_id": user_id,
        "ticker": ticker.upper(),
        "side": side,
        "quantity": quantity,
        "price": price,
        "executed_at": now,
    }


async def get_trades(
    db: aiosqlite.Connection, user_id: str = "default", limit: int = 50
) -> list[dict]:
    """Get recent trades, newest first."""
    rows = await db.execute_fetchall(
        "SELECT * FROM trades WHERE user_id = ? ORDER BY executed_at DESC LIMIT ?",
        (user_id, limit),
    )
    return [dict(row) for row in rows]


# --- Portfolio Snapshots ---


async def record_snapshot(
    db: aiosqlite.Connection, user_id: str, total_value: float
) -> None:
    """Record a portfolio value snapshot."""
    await db.execute(
        "INSERT INTO portfolio_snapshots (id, user_id, total_value, recorded_at) "
        "VALUES (?, ?, ?, ?)",
        (str(uuid4()), user_id, total_value, _now()),
    )
    await db.commit()


async def get_snapshots(
    db: aiosqlite.Connection, user_id: str = "default", limit: int = 500
) -> list[dict]:
    """Get recent portfolio snapshots, newest first."""
    rows = await db.execute_fetchall(
        "SELECT * FROM portfolio_snapshots WHERE user_id = ? ORDER BY recorded_at DESC LIMIT ?",
        (user_id, limit),
    )
    return [dict(row) for row in rows]


# --- Chat Messages ---


async def save_chat_message(
    db: aiosqlite.Connection,
    user_id: str,
    role: str,
    content: str,
    actions: str | None = None,
) -> dict:
    """Save a chat message and return it as a dict."""
    msg_id = str(uuid4())
    now = _now()
    await db.execute(
        "INSERT INTO chat_messages (id, user_id, role, content, actions, created_at) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        (msg_id, user_id, role, content, actions, now),
    )
    await db.commit()
    return {
        "id": msg_id,
        "user_id": user_id,
        "role": role,
        "content": content,
        "actions": actions,
        "created_at": now,
    }


async def get_chat_history(
    db: aiosqlite.Connection, user_id: str = "default", limit: int = 20
) -> list[dict]:
    """Get recent chat messages, oldest first."""
    rows = await db.execute_fetchall(
        "SELECT * FROM chat_messages WHERE user_id = ? ORDER BY created_at DESC LIMIT ?",
        (user_id, limit),
    )
    # Return in chronological order
    return [dict(row) for row in reversed(rows)]
