"""Keeps conversations in memory. The database replaces this file in Phase 5."""

import secrets
from threading import Lock

from app.llm.base import Message
from app.masking.vault import Vault

MAX_CONVERSATIONS = 200


class Conversation:
    """One chat: the vault with its real values, and its messages in masked form only."""

    def __init__(self) -> None:
        self.vault = Vault()
        self.messages: list[Message] = []
        self.lock = Lock()


_conversations: dict[str, Conversation] = {}


def start_conversation() -> str:
    """Start an empty conversation and return its ID."""
    if len(_conversations) >= MAX_CONVERSATIONS:
        _conversations.pop(next(iter(_conversations)))  # forget the oldest one
    # There is no login until Phase 5, so whoever has the ID can use the conversation. That is
    # why it must be impossible to guess.
    conversation_id = secrets.token_urlsafe(16)
    _conversations[conversation_id] = Conversation()
    return conversation_id


def find_conversation(conversation_id: str) -> Conversation | None:
    return _conversations.get(conversation_id)
