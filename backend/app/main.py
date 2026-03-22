"""FastAPI application for FinAlly."""

import asyncio
import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.db import get_db, get_watchlist
from app.market import PriceCache, create_market_data_source, create_stream_router
from app.routes import chat, health, portfolio, watchlist
from app.services.snapshots import snapshot_loop

logger = logging.getLogger(__name__)

# Single PriceCache instance shared across the app
price_cache = PriceCache()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown logic."""
    # Initialize database
    db = await get_db()
    tickers = await get_watchlist(db)
    await db.close()

    # Initialize market data source
    source = create_market_data_source(price_cache)
    await source.start(tickers)

    # Store on app state for route access
    app.state.price_cache = price_cache
    app.state.market_source = source

    # Start background snapshot task
    snapshot_task = asyncio.create_task(snapshot_loop(price_cache))

    yield

    # Shutdown
    snapshot_task.cancel()
    try:
        await snapshot_task
    except asyncio.CancelledError:
        pass
    await source.stop()


app = FastAPI(title="FinAlly", version="0.1.0", lifespan=lifespan)

# CORS (allow all for development)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health.router)
app.include_router(portfolio.router)
app.include_router(watchlist.router)
app.include_router(chat.router)

# SSE streaming router (shares the same price_cache instance)
app.include_router(create_stream_router(price_cache))

# Serve static files if the directory exists (frontend build)
static_dir = Path(__file__).resolve().parent.parent / "static"
if static_dir.is_dir():
    app.mount("/", StaticFiles(directory=str(static_dir), html=True), name="static")
