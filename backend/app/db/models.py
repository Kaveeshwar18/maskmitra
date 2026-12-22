"""The tables. Real values are only in vault_entries, and there they are encrypted."""

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, UniqueConstraint, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    type_annotation_map = {datetime: DateTime(timezone=True)}


class User(Base):
    __tablename__ = "users"
    __table_args__ = (CheckConstraint("role IN ('user', 'admin')", name="role_is_known"),)

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    email: Mapped[str] = mapped_column(unique=True)
    password_hash: Mapped[str]
    role: Mapped[str] = mapped_column(default="user")
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())


class Conversation(Base):
    __tablename__ = "conversations"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    # CASCADE: the database deletes what belongs to a user or a conversation along with it.
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    title: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())


class Message(Base):
    __tablename__ = "messages"

    id: Mapped[int] = mapped_column(primary_key=True)
    conversation_id: Mapped[UUID] = mapped_column(
        ForeignKey("conversations.id", ondelete="CASCADE"), index=True
    )
    role: Mapped[str]
    masked_text: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())


class VaultEntry(Base):
    __tablename__ = "vault_entries"
    # The database itself refuses two values for one label, and two labels for one value. The
    # second rule needs value_hash, because encrypting a value twice gives two different texts.
    __table_args__ = (
        UniqueConstraint("conversation_id", "label"),
        UniqueConstraint("conversation_id", "value_hash"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    conversation_id: Mapped[UUID] = mapped_column(
        ForeignKey("conversations.id", ondelete="CASCADE")
    )
    label: Mapped[str]
    data_type: Mapped[str]
    encrypted_value: Mapped[str]
    value_hash: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())


class CheckedMessage(Base):
    """One row for each message that was checked, without its text.

    Counting the messages table instead would make the totals shrink when a chat is deleted.
    """

    __tablename__ = "checked_messages"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())


class DetectionEvent(Base):
    """What was found, but never the value. The admin dashboard counts these."""

    __tablename__ = "detection_events"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    data_type: Mapped[str]
    detector: Mapped[str]
    confidence: Mapped[float]
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
