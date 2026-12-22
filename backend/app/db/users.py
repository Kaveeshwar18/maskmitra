"""Saves and finds accounts."""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert

from app.core.login import hash_password
from app.db.engine import open_session
from app.db.models import User


def create_user(email: str, password: str, role: str = "user") -> UUID | None:
    """Save a new account and return its ID, or None if the email already has an account."""
    account = {"email": email, "password_hash": hash_password(password), "role": role}
    # Without "on conflict", the database would write the email into its error log.
    command = insert(User).values(account).on_conflict_do_nothing(index_elements=[User.email])
    with open_session() as db:
        return db.scalar(command.returning(User.id))


def find_user(email: str) -> User | None:
    with open_session() as db:
        return db.scalar(select(User).where(User.email == email))


def get_user(user_id: UUID) -> User | None:
    with open_session() as db:
        return db.get(User, user_id)
