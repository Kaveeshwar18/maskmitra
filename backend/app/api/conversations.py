"""/api/conversations lists, opens and deletes the user's own saved chats."""

from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, Response
from pydantic import BaseModel, Field

from app.api.auth import CurrentUser
from app.db import conversations
from app.masking.mask import restore

router = APIRouter(prefix="/api/conversations")


class ConversationInfo(BaseModel):
    id: UUID
    title: str
    created_at: datetime

    model_config = {"from_attributes": True}


class SavedMessage(BaseModel):
    role: str
    masked_text: str
    text: str = Field(repr=False)  # holds real values, so it is never printed


@router.get("")
def list_conversations(user: CurrentUser) -> list[ConversationInfo]:
    return conversations.list_conversations(user.id)


@router.get("/{conversation_id}")
def open_conversation(
    conversation_id: UUID, user: CurrentUser, response: Response
) -> list[SavedMessage]:
    """Return the messages, each one as the AI saw it and with the real values back."""
    response.headers["Cache-Control"] = "no-store"  # keeps real values out of the browser's files
    vault, messages = conversations.load_conversation(user.id, conversation_id)
    return [
        SavedMessage(
            role=message["role"],
            masked_text=message["content"],
            text=restore(message["content"], vault),
        )
        for message in messages
    ]


@router.delete("/{conversation_id}", status_code=204)
def delete_conversation(conversation_id: UUID, user: CurrentUser) -> None:
    """Delete the messages and the stored values of a conversation for good."""
    conversations.delete_conversation(user.id, conversation_id)
