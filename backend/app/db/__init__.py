"""Database module for FinAlly."""

from app.db.connection import get_db
from app.db.repositories import (
    add_to_watchlist,
    delete_position,
    get_chat_history,
    get_position,
    get_positions,
    get_snapshots,
    get_trades,
    get_user_profile,
    get_watchlist,
    record_snapshot,
    record_trade,
    remove_from_watchlist,
    save_chat_message,
    update_cash_balance,
    upsert_position,
)
from app.db.schema import create_tables
from app.db.seed import seed_data

__all__ = [
    "add_to_watchlist",
    "create_tables",
    "delete_position",
    "get_chat_history",
    "get_db",
    "get_position",
    "get_positions",
    "get_snapshots",
    "get_trades",
    "get_user_profile",
    "get_watchlist",
    "record_snapshot",
    "record_trade",
    "remove_from_watchlist",
    "save_chat_message",
    "seed_data",
    "update_cash_balance",
    "upsert_position",
]
