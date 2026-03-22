"""Default seed data for a fresh database."""

from datetime import UTC, datetime
from uuid import uuid4

import aiosqlite

DEFAULT_TICKERS = ["AAPL", "GOOGL", "MSFT", "AMZN", "TSLA", "NVDA", "META", "JPM", "V", "NFLX"]


async def seed_data(db: aiosqlite.Connection) -> None:
    """Insert default user profile and watchlist if not present."""
    now = datetime.now(UTC).isoformat()

    # Seed default user if not exists
    row = await db.execute_fetchall(
        "SELECT id FROM users_profile WHERE id = ?", ("default",)
    )
    if not row:
        await db.execute(
            "INSERT INTO users_profile (id, cash_balance, created_at) VALUES (?, ?, ?)",
            ("default", 10000.0, now),
        )

    # Seed watchlist if empty for default user
    row = await db.execute_fetchall(
        "SELECT id FROM watchlist WHERE user_id = ?", ("default",)
    )
    if not row:
        for ticker in DEFAULT_TICKERS:
            await db.execute(
                "INSERT INTO watchlist (id, user_id, ticker, added_at) VALUES (?, ?, ?, ?)",
                (str(uuid4()), "default", ticker, now),
            )

    await db.commit()
