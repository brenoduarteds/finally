"""Chat endpoint with LLM integration."""

from fastapi import APIRouter, Request
from pydantic import BaseModel

from app.llm import process_chat_message

router = APIRouter(prefix="/api", tags=["chat"])


class ChatRequest(BaseModel):
    message: str


@router.post("/chat")
async def chat(body: ChatRequest, request: Request):
    """Process a chat message through the LLM."""
    price_cache = request.app.state.price_cache
    market_source = request.app.state.market_source

    result = await process_chat_message(
        user_message=body.message,
        price_cache=price_cache,
        market_source=market_source,
    )
    return result
