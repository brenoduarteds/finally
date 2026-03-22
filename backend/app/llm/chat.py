"""Main chat processing: context building, LLM call, action execution."""

import json
import logging

from app.db import (
    add_to_watchlist,
    get_chat_history,
    get_db,
    get_watchlist,
    remove_from_watchlist,
    save_chat_message,
)
from app.market import PriceCache
from app.services.portfolio import execute_trade, get_portfolio

from .client import call_llm, get_mock_response, is_mock_mode
from .prompts import build_portfolio_context, build_system_prompt

logger = logging.getLogger(__name__)


async def process_chat_message(
    user_message: str,
    price_cache: PriceCache,
    market_source=None,
    user_id: str = "default",
) -> dict:
    """Process a user chat message end-to-end.

    1. Load portfolio context
    2. Load conversation history
    3. Call LLM (or mock)
    4. Auto-execute any trades and watchlist changes
    5. Save messages to DB
    6. Return response dict
    """
    # Save user message
    db = await get_db()
    try:
        await save_chat_message(db, user_id, "user", user_message)

        # Build context
        portfolio = await get_portfolio(price_cache, user_id)
        watchlist = await get_watchlist(db, user_id)
        prices = price_cache.get_all()

        # Load recent chat history
        history = await get_chat_history(db, user_id, limit=20)
    finally:
        await db.close()

    # Build messages for LLM
    context = build_portfolio_context(portfolio, watchlist, prices)

    if is_mock_mode():
        llm_response = get_mock_response(user_message)
    else:
        messages = [
            {"role": "system", "content": build_system_prompt() + "\n\n" + context},
        ]
        # Add conversation history (skip the message we just saved)
        for msg in history[:-1]:
            messages.append({"role": msg["role"], "content": msg["content"]})
        messages.append({"role": "user", "content": user_message})

        llm_response = call_llm(messages)

    # Auto-execute trades
    executed_trades = []
    trade_errors = []
    for trade_action in llm_response.trades:
        result = await execute_trade(
            ticker=trade_action.ticker,
            quantity=trade_action.quantity,
            side=trade_action.side,
            price_cache=price_cache,
            user_id=user_id,
        )
        if result["success"]:
            executed_trades.append(result["trade"])
        else:
            trade_errors.append(
                f"{trade_action.side} {trade_action.quantity} "
                f"{trade_action.ticker}: {result['error']}"
            )

    # Auto-execute watchlist changes
    executed_watchlist = []
    db = await get_db()
    try:
        for wl_action in llm_response.watchlist_changes:
            ticker = wl_action.ticker.upper()
            if wl_action.action == "add":
                await add_to_watchlist(db, user_id, ticker)
                if market_source:
                    await market_source.add_ticker(ticker)
                executed_watchlist.append({"ticker": ticker, "action": "add"})
            elif wl_action.action == "remove":
                await remove_from_watchlist(db, user_id, ticker)
                if market_source:
                    await market_source.remove_ticker(ticker)
                executed_watchlist.append({"ticker": ticker, "action": "remove"})

        # Build response message (append errors if any)
        response_message = llm_response.message
        if trade_errors:
            response_message += "\n\nSome trades could not be executed:\n" + "\n".join(
                f"- {e}" for e in trade_errors
            )

        # Build actions dict for storage
        actions = None
        if executed_trades or executed_watchlist:
            actions = {}
            if executed_trades:
                actions["trades"] = executed_trades
            if executed_watchlist:
                actions["watchlist_changes"] = executed_watchlist

        # Save assistant message
        actions_json = json.dumps(actions) if actions else None
        await save_chat_message(db, user_id, "assistant", response_message, actions_json)
    finally:
        await db.close()

    return {
        "message": response_message,
        "trades": executed_trades,
        "watchlist_changes": executed_watchlist,
    }
