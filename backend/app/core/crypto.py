"""Encrypts private values, and makes hashes that need a key.

One secret in .env, ENCRYPTION_KEY, gives a separate key for each job. So no key has two jobs.
"""

import base64
import hmac

from cryptography.fernet import Fernet

from app.core.settings import SettingsError, required


def make_key(job: str) -> bytes:
    """Return the key for one job. The same secret and job always give the same key."""
    secret = required("ENCRYPTION_KEY")
    if len(secret) < 32:
        raise SettingsError("ENCRYPTION_KEY is too short. Make one as .env.example explains.")
    return hmac.digest(secret.encode(), job.encode(), "sha256")


def fernet(job: str) -> Fernet:
    return Fernet(base64.urlsafe_b64encode(make_key(job)))


def encrypt(value: str) -> str:
    return fernet("values").encrypt(value.encode()).decode()


def decrypt(encrypted_value: str) -> str:
    return fernet("values").decrypt(encrypted_value).decode()


def keyed_hash(text: str) -> str:
    """Turn text into a code that is the same every time, and that only our key can make.

    A plain hash of a phone number is easy to undo: try all 10-digit numbers and compare.
    """
    return hmac.digest(make_key("hashes"), text.encode(), "sha256").hex()
