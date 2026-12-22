"""Checks passwords, and makes the token that shows who is logged in."""

from uuid import UUID

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from cryptography.fernet import InvalidToken

from app.core.crypto import fernet

LOGIN_SECONDS = 12 * 60 * 60

_argon2 = PasswordHasher()  # slow on purpose, so guessing many passwords takes very long


def hash_password(password: str) -> str:
    return _argon2.hash(password)


def password_is_right(password: str, password_hash: str) -> bool:
    try:
        return _argon2.verify(password_hash, password)
    except VerifyMismatchError:
        return False


def make_token(user_id: UUID) -> str:
    """The token holds the user's ID and the time. Nobody can make or change one without our key."""
    return fernet("logins").encrypt(user_id.bytes).decode()


def read_token(token: str) -> UUID | None:
    """Return the user's ID, or None if the token is too old or not from us."""
    try:
        return UUID(bytes=fernet("logins").decrypt(token, ttl=LOGIN_SECONDS))
    except InvalidToken:
        return None
