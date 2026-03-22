"""Database connection management with lazy initialization."""

import os
from pathlib import Path

import aiosqlite

from app.db.schema import create_tables
from app.db.seed import seed_data

# Default path: db/finally.db relative to project root (one level above backend/)
_DEFAULT_DB_PATH = str(Path(__file__).resolve().parents[3] / "db" / "finally.db")

# Allow override via environment variable
DB_PATH: str = os.environ.get("FINALLY_DB_PATH", _DEFAULT_DB_PATH)

_initialized: set[str] = set()


async def get_db(db_path: str | None = None) -> aiosqlite.Connection:
    """Return an aiosqlite connection, initializing schema and seed on first use."""
    path = db_path or DB_PATH

    # Ensure the directory exists for file-based databases
    if path != ":memory:":
        Path(path).parent.mkdir(parents=True, exist_ok=True)

    db = await aiosqlite.connect(path)
    db.row_factory = aiosqlite.Row

    # Lazy init: create tables and seed on first connection per path
    if path not in _initialized:
        await create_tables(db)
        await seed_data(db)
        _initialized.add(path)

    return db
