"""POST /api/chat hides private data, asks the AI, and puts the real values back."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from app.api.mask import MaskRequest
from app.core.limits import RateLimit
from app.db.memory import find_conversation, start_conversation
from app.llm.base import LLM, Message
from app.llm.choose import get_llm
from app.masking.mask import mask, private_types, restore

MAX_HISTORY = 20  # earlier messages sent along, so a long chat stays within the AI's limits

limit = RateLimit(per_minute=20)
router = APIRouter(prefix="/api", dependencies=[Depends(limit)])


class ChatRequest(MaskRequest):
    conversation_id: str | None = Field(
        default=None, description="Leave this out to start a new conversation."
    )

    model_config = {"json_schema_extra": {"examples": [{"text": "My PAN is ABCDE1234F"}]}}


class ChatResponse(BaseModel):
    conversation_id: str
    reply: str = Field(repr=False)  # holds real values, so it is never printed
    masked_text: str
    types: list[str]


@router.post("/chat")
def chat(request: ChatRequest, llm: Annotated[LLM, Depends(get_llm)]) -> ChatResponse:
    """Hide private data, ask the AI, and put the real values back into its reply."""
    conversation_id = request.conversation_id or start_conversation()
    conversation = find_conversation(conversation_id)
    if conversation is None:
        raise HTTPException(
            404, "The app no longer has this chat. Send the message again to start a new one."
        )

    # One message at a time. Two at once could give the same label to two different values.
    with conversation.lock:
        masked_text, matches = mask(request.text, conversation.vault)
        question: Message = {"role": "user", "content": masked_text}
        masked_reply = llm.reply([*conversation.messages[-MAX_HISTORY:], question])
        # Saved only now, so a failed call leaves no question without an answer behind.
        conversation.messages += [question, {"role": "assistant", "content": masked_reply}]

    return ChatResponse(
        conversation_id=conversation_id,
        reply=restore(masked_reply, conversation.vault),
        masked_text=masked_text,
        types=private_types(matches),
    )
