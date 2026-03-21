# FinAlly — The Finance Ally

An AI-powered trading workstation that streams live market data, simulates portfolio trading, and integrates an LLM chat assistant for natural-language trade analysis and execution.

Built entirely by coding agents as a capstone project for an agentic AI coding course.

## Features (Planned)

- **Live price streaming** via SSE with real-time animations
- **Simulated portfolio** — virtual cash, market orders, instant fills
- **Portfolio visualizations** — heatmap, P&L chart, positions table
- **AI chat assistant** — analyzes holdings, suggests and executes trades
- **Watchlist management** — track tickers manually or via AI
- **Dark terminal aesthetic** — Bloomberg-inspired, data-dense layout

## Current Status

The **market data backend** is complete — a GBM price simulator with correlated sector moves, optional real data via Polygon.io, thread-safe caching, and SSE streaming. See [`planning/MARKET_DATA_SUMMARY.md`](planning/MARKET_DATA_SUMMARY.md) for details.

## Tech Stack

| Layer | Technology |
|-------|------------|
| Backend | FastAPI, Python 3.12+, uv |
| Market Data | GBM simulator (default) or Polygon.io via Massive |
| AI | LiteLLM + OpenRouter (Cerebras inference) |
| Frontend | Next.js, TypeScript, Tailwind CSS *(planned)* |
| Database | SQLite *(planned)* |
| Deployment | Docker *(planned)* |

## Quick Start

```bash
cd backend
uv sync --extra dev
uv run market_data_demo.py   # Live terminal dashboard with 10 tickers
```

## Running Tests

```bash
cd backend
uv run --extra dev pytest -v          # 73 tests
uv run --extra dev pytest --cov=app   # With coverage (84%)
uv run --extra dev ruff check app/    # Lint
```

## Project Structure

```
finally/
├── backend/          # FastAPI + market data subsystem
│   ├── app/market/   # Price simulator, cache, SSE streaming
│   └── tests/        # 73 tests across 6 modules
├── planning/         # Architecture docs and design decisions
├── CLAUDE.md         # Agent instructions
└── LICENSE           # MIT
```

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `OPENROUTER_API_KEY` | For AI chat | OpenRouter API key |
| `MASSIVE_API_KEY` | No | Polygon.io key for real market data; omit to use simulator |

## License

[MIT](LICENSE)
