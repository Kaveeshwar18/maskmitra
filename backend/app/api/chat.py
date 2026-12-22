"""POST /api/chat hides private data, asks the AI, and puts the real values back."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from app.api.auth import CurrentUser
from app.api.mask import MaskRequest
from app.core.limits import RateLimit
from app.db.conversations import load_conversation, save_exchange
from app.llm.base import LLM, Message
from app.llm.choose import get_llm
from app.masking.mask import mask, private_types, restore
from app.masking.vault import Vault

MAX_HISTORY = 20  # earlier messages sent along, so a long chat stays within the AI's limits

limit = RateLimit(20)
router = APIRouter(prefix="/api")


class ChatRequest(MaskRequest):
    conversation_id: UUID | None = Field(
        default=None, description="Leave this out to start a new conversation."
    )

    model_config = {"json_schema_extra": {"examples": [{"text": "My PAN is ABCDE1234F"}]}}


class ChatResponse(BaseModel):
    conversation_id: UUID
    reply: str = Field(repr=False)  # holds real values, so it is never printed
    masked_text: str
    types: list[str]


@router.post("/chat")
def chat(
    request: ChatRequest, user: CurrentUser, llm: Annotated[LLM, Depends(get_llm)]
) -> ChatResponse:
    """Hide private data, ask the AI, and put the real values back into its reply."""
    limit.check(user.id)
    vault, history = Vault(), []
    if request.conversation_id:
        vault, history = load_conversation(user.id, request.conversation_id, MAX_HISTORY)

    masked_text, matches = mask(request.text, vault)
    question: Message = {"role": "user", "content": masked_text}
    # No database connection is in use while waiting for the AI, which can take a minute.
    answer: Message = {"role": "assistant", "content": llm.reply([*history, question])}

    # Saved only now, so a failed call leaves no question without an answer behind.
    conversation_id = save_exchange(
        user.id, request.conversation_id, [question, answer], vault, matches
    )
    return ChatResponse(
        conversation_id=conversation_id,
        reply=restore(answer["content"], vault),
        masked_text=masked_text,
        types=private_types(matches),
    )
