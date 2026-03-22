"""Core LLM calling logic via LiteLLM."""

import logging
import os

from litellm import completion

from .models import LLMResponse

logger = logging.getLogger(__name__)

MODEL = "openrouter/openai/gpt-oss-120b"
EXTRA_BODY = {"provider": {"order": ["cerebras"]}}


def is_mock_mode() -> bool:
    return os.getenv("LLM_MOCK", "false").lower() == "true"


def get_mock_response(user_message: str) -> LLMResponse:
    """Return deterministic mock responses for testing."""
    msg_lower = user_message.lower()

    if "buy" in msg_lower:
        return LLMResponse(
            message="I've executed a buy order for you.",
            trades=[{"ticker": "AAPL", "side": "buy", "quantity": 1}],
            watchlist_changes=[],
        )
    elif "sell" in msg_lower:
        return LLMResponse(
            message="I've executed a sell order for you.",
            trades=[{"ticker": "AAPL", "side": "sell", "quantity": 1}],
            watchlist_changes=[],
        )
    elif "watch" in msg_lower or "add" in msg_lower:
        return LLMResponse(
            message="I've updated your watchlist.",
            trades=[],
            watchlist_changes=[{"ticker": "PYPL", "action": "add"}],
        )
    else:
        return LLMResponse(
            message=(
                f"I'm your AI trading assistant. You said: {user_message}. "
                "How can I help with your portfolio?"
            ),
            trades=[],
            watchlist_changes=[],
        )


def call_llm(messages: list[dict]) -> LLMResponse:
    """Call the LLM via LiteLLM/OpenRouter/Cerebras."""
    try:
        response = completion(
            model=MODEL,
            messages=messages,
            response_format=LLMResponse,
            reasoning_effort="low",
            extra_body=EXTRA_BODY,
        )
        content = response.choices[0].message.content
        return LLMResponse.model_validate_json(content)
    except Exception as e:
        logger.error(f"LLM call failed: {e}")
        return LLMResponse(
            message="I'm sorry, I encountered an error processing your request. Please try again.",
            trades=[],
            watchlist_changes=[],
        )
