"""System prompt and context builders for the LLM."""


def build_system_prompt() -> str:
    return """You are FinAlly, an AI trading assistant in a simulated trading environment.
You help users analyze their portfolio, suggest trades, and execute them.

IMPORTANT:
- This is a simulation with virtual money. Stakes are zero.
- When the user asks to buy or sell, execute the trade immediately.
- Be concise and data-driven in your analysis.
- Always respond with valid JSON matching the required schema.

You can:
- Analyze portfolio composition, risk concentration, and P&L
- Suggest and execute trades
- Add or remove tickers from the watchlist
- Provide market commentary based on current prices

When executing trades, include them in the "trades" array.
When modifying the watchlist, include changes in the "watchlist_changes" array."""


def build_portfolio_context(portfolio: dict, watchlist: list[str], prices: dict) -> str:
    """Build context string with current portfolio state."""
    lines = ["CURRENT PORTFOLIO STATE:"]
    lines.append(f"Cash: ${portfolio['cash_balance']:,.2f}")
    lines.append(f"Total Value: ${portfolio['total_value']:,.2f}")

    if portfolio["positions"]:
        lines.append("\nPOSITIONS:")
        for pos in portfolio["positions"]:
            lines.append(
                f"  {pos['ticker']}: {pos['quantity']} shares @ avg ${pos['avg_cost']:.2f}, "
                f"current ${pos['current_price']:.2f}, "
                f"P&L ${pos['unrealized_pnl']:.2f} ({pos['pnl_percent']:.1f}%)"
            )
    else:
        lines.append("\nNo positions. Full cash.")

    lines.append(f"\nWATCHLIST: {', '.join(watchlist)}")

    if prices:
        lines.append("\nCURRENT PRICES:")
        for ticker, price_data in prices.items():
            if hasattr(price_data, "price"):
                lines.append(f"  {ticker}: ${price_data.price:.2f}")
            elif isinstance(price_data, dict):
                lines.append(f"  {ticker}: ${price_data.get('price', 0):.2f}")

    return "\n".join(lines)
