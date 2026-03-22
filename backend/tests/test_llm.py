"""Tests for the LLM chat integration module."""

import json
from unittest.mock import MagicMock, patch

import pytest

from app.llm.client import call_llm, get_mock_response, is_mock_mode
from app.llm.models import LLMResponse, TradeAction, WatchlistAction
from app.llm.prompts import build_portfolio_context, build_system_prompt


# ── Model Tests ──────────────────────────────────────────────────────────────


class TestLLMResponse:
    def test_basic_message_only(self):
        r = LLMResponse(message="hello")
        assert r.message == "hello"
        assert r.trades == []
        assert r.watchlist_changes == []

    def test_with_trades(self):
        r = LLMResponse(
            message="Done",
            trades=[TradeAction(ticker="AAPL", side="buy", quantity=10)],
        )
        assert len(r.trades) == 1
        assert r.trades[0].ticker == "AAPL"

    def test_with_watchlist_changes(self):
        r = LLMResponse(
            message="Added",
            watchlist_changes=[WatchlistAction(ticker="PYPL", action="add")],
        )
        assert len(r.watchlist_changes) == 1

    def test_json_roundtrip(self):
        r = LLMResponse(
            message="hi",
            trades=[TradeAction(ticker="MSFT", side="sell", quantity=5)],
            watchlist_changes=[],
        )
        json_str = r.model_dump_json()
        parsed = LLMResponse.model_validate_json(json_str)
        assert parsed.trades[0].quantity == 5

    def test_from_json_string(self):
        json_str = (
            '{"message": "hi", "trades": [{"ticker": "MSFT", "side": "sell", "quantity": 5}],'
            ' "watchlist_changes": []}'
        )
        r = LLMResponse.model_validate_json(json_str)
        assert r.trades[0].quantity == 5

    def test_fractional_quantity(self):
        t = TradeAction(ticker="AAPL", side="buy", quantity=0.5)
        assert t.quantity == 0.5


# ── Prompt Tests ─────────────────────────────────────────────────────────────


class TestPrompts:
    def test_system_prompt_not_empty(self):
        prompt = build_system_prompt()
        assert "FinAlly" in prompt
        assert len(prompt) > 100

    def test_portfolio_context_with_positions(self):
        portfolio = {
            "cash_balance": 5000.0,
            "total_value": 15000.0,
            "positions": [
                {
                    "ticker": "AAPL",
                    "quantity": 10,
                    "avg_cost": 190.0,
                    "current_price": 195.0,
                    "unrealized_pnl": 50.0,
                    "pnl_percent": 2.6,
                }
            ],
        }
        ctx = build_portfolio_context(portfolio, ["AAPL", "GOOGL"], {})
        assert "AAPL" in ctx
        assert "$5,000.00" in ctx

    def test_portfolio_context_no_positions(self):
        portfolio = {"cash_balance": 10000.0, "total_value": 10000.0, "positions": []}
        ctx = build_portfolio_context(portfolio, ["AAPL"], {})
        assert "No positions" in ctx

    def test_portfolio_context_with_prices(self):
        portfolio = {"cash_balance": 10000.0, "total_value": 10000.0, "positions": []}
        prices = {"AAPL": MagicMock(price=190.0)}
        ctx = build_portfolio_context(portfolio, ["AAPL"], prices)
        assert "$190.00" in ctx


# ── Client Tests ─────────────────────────────────────────────────────────────


class TestMockMode:
    def test_is_mock_mode_false(self, monkeypatch):
        monkeypatch.delenv("LLM_MOCK", raising=False)
        assert not is_mock_mode()

    def test_is_mock_mode_true(self, monkeypatch):
        monkeypatch.setenv("LLM_MOCK", "true")
        assert is_mock_mode()

    def test_is_mock_mode_false_explicit(self, monkeypatch):
        monkeypatch.setenv("LLM_MOCK", "false")
        assert not is_mock_mode()


class TestMockResponse:
    def test_mock_buy(self):
        r = get_mock_response("buy some AAPL")
        assert len(r.trades) == 1
        assert r.trades[0].side == "buy"

    def test_mock_sell(self):
        r = get_mock_response("sell AAPL")
        assert len(r.trades) == 1
        assert r.trades[0].side == "sell"

    def test_mock_watchlist(self):
        r = get_mock_response("add PYPL to watchlist")
        assert len(r.watchlist_changes) == 1

    def test_mock_generic(self):
        r = get_mock_response("hello")
        assert r.trades == []
        assert r.watchlist_changes == []
        assert "hello" in r.message


class TestCallLLM:
    @patch("app.llm.client.completion")
    def test_success(self, mock_completion):
        llm_resp = LLMResponse(
            message="Bought AAPL",
            trades=[TradeAction(ticker="AAPL", side="buy", quantity=10)],
        )
        mock_choice = MagicMock()
        mock_choice.message.content = llm_resp.model_dump_json()
        mock_completion.return_value = MagicMock(choices=[mock_choice])

        resp = call_llm([{"role": "user", "content": "buy AAPL"}])
        assert isinstance(resp, LLMResponse)
        assert resp.message == "Bought AAPL"
        assert len(resp.trades) == 1
        mock_completion.assert_called_once()

    @patch("app.llm.client.completion")
    def test_api_error_returns_fallback(self, mock_completion):
        mock_completion.side_effect = Exception("API timeout")

        resp = call_llm([{"role": "user", "content": "test"}])
        assert isinstance(resp, LLMResponse)
        assert "error" in resp.message.lower() or "sorry" in resp.message.lower()
        assert resp.trades == []

    @patch("app.llm.client.completion")
    def test_correct_params(self, mock_completion):
        llm_resp = LLMResponse(message="OK")
        mock_choice = MagicMock()
        mock_choice.message.content = llm_resp.model_dump_json()
        mock_completion.return_value = MagicMock(choices=[mock_choice])

        messages = [{"role": "user", "content": "hello"}]
        call_llm(messages)

        call_args = mock_completion.call_args
        assert call_args.kwargs["model"] == "openrouter/openai/gpt-oss-120b"
        assert call_args.kwargs["messages"] == messages
