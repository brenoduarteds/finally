"""LLM chat integration module."""

from app.llm import env  # noqa: F401 — ensure .env is loaded
from app.llm.chat import process_chat_message

__all__ = ["process_chat_message"]
