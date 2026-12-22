"""Count checked messages

Create Date: 2026-12-22
"""

import sqlalchemy as sa
from alembic import op

revision = "0002"
down_revision = "0001"


def upgrade() -> None:
    op.create_table(
        "checked_messages",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_checked_messages_user_id", "checked_messages", ["user_id"])
    # Messages from before this table existed count too.
    op.execute(
        "INSERT INTO checked_messages (user_id, created_at) "
        "SELECT conversations.user_id, messages.created_at FROM messages "
        "JOIN conversations ON conversations.id = messages.conversation_id "
        "WHERE messages.role = 'user' ORDER BY messages.id"
    )


def downgrade() -> None:
    op.drop_table("checked_messages")
