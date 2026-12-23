"""Loads and saves conversations: messages in masked form only, and real values encrypted."""

from uuid import UUID, uuid4

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.crypto import decrypt, encrypt, keyed_hash
from app.db.engine import open_session
from app.db.models import CheckedMessage, Conversation, DetectionEvent, Message, VaultEntry
from app.detection.base import Match
from app.llm import base as llm
from app.masking.vault import Vault, clean


def find_conversation(
    db: Session, user_id: UUID, conversation_id: UUID, lock: bool = False
) -> Conversation:
    """Return the user's own conversation. Every request for a conversation goes through here.

    Somebody else's conversation gets the same answer as one that does not exist.
    """
    query = select(Conversation).where(
        Conversation.id == conversation_id, Conversation.user_id == user_id
    )
    conversation = db.scalar(query.with_for_update() if lock else query)
    if conversation is None:
        raise HTTPException(404, "This chat was not found. It may have been deleted.")
    return conversation


def list_conversations(user_id: UUID) -> list[Conversation]:
    """The user's own conversations, newest first."""
    query = select(Conversation).where(Conversation.user_id == user_id)
    with open_session() as db:
        return list(db.scalars(query.order_by(Conversation.created_at.desc())))


def load_conversation(
    user_id: UUID, conversation_id: UUID, latest: int | None = None
) -> tuple[Vault, list[llm.Message]]:
    """Return the vault with the real values, and all or only the latest messages, oldest first."""
    vault = Vault()
    with open_session() as db:
        find_conversation(db, user_id, conversation_id)
        entries = select(VaultEntry).where(VaultEntry.conversation_id == conversation_id)
        for entry in db.scalars(entries.order_by(VaultEntry.id)):
            vault.add(entry.label, entry.data_type, decrypt(entry.encrypted_value))
        messages = select(Message).where(Message.conversation_id == conversation_id)
        newest_first = db.scalars(messages.order_by(Message.id.desc()).limit(latest)).all()
    return vault, [{"role": m.role, "content": m.masked_text} for m in reversed(newest_first)]


def save_exchange(
    user_id: UUID,
    conversation_id: UUID | None,
    exchange: list[llm.Message],
    vault: Vault,
    matches: list[Match] | None,
) -> UUID:
    """Save a question with its answer, and return the ID of the conversation.

    matches is None for the made-up chats of a demo account. They do not count in the dashboard.
    """
    try:
        with open_session() as db:
            if conversation_id is None:
                conversation = _start_conversation(db, user_id, title=exchange[0]["content"])
            else:
                # The lock makes two answers at the same time wait for each other.
                conversation = find_conversation(db, user_id, conversation_id, lock=True)
            db.add_all(
                Message(conversation_id=conversation.id, role=m["role"], masked_text=m["content"])
                for m in exchange
            )
            db.add_all(_encrypted_entry(conversation.id, *new) for new in vault.new)
            if matches is not None:
                db.add(CheckedMessage(user_id=user_id))
                db.add_all(_event(user_id, match) for match in matches if match.data_type != "TEXT")
            return conversation.id
    except IntegrityError:
        # Two messages at once, in two windows, gave one label to two values. See VaultEntry.
        raise HTTPException(
            409, "Another message was sent in this chat at the same time. Please try again."
        ) from None


def delete_conversation(user_id: UUID, conversation_id: UUID) -> None:
    """Delete a conversation. The database deletes its messages and stored values with it."""
    with open_session() as db:
        db.delete(find_conversation(db, user_id, conversation_id))


def _start_conversation(db: Session, user_id: UUID, title: str) -> Conversation:
    one_line = " ".join(title.split())
    conversation = Conversation(id=uuid4(), user_id=user_id, title=one_line[:80])
    db.add(conversation)
    db.flush()  # it has to be in the database before anything can point to it
    return conversation


def _event(user_id: UUID, match: Match) -> DetectionEvent:
    return DetectionEvent(
        user_id=user_id,
        data_type=match.data_type,
        detector=match.detector,
        confidence=match.confidence,
    )


def _encrypted_entry(conversation_id: UUID, label: str, data_type: str, value: str) -> VaultEntry:
    return VaultEntry(
        conversation_id=conversation_id,
        label=label,
        data_type=data_type,
        encrypted_value=encrypt(value),
        # With the conversation's ID inside, the same phone number in two chats gives two hashes.
        value_hash=keyed_hash(f"{conversation_id} {data_type} {clean(data_type, value)}"),
    )
