"""Finds email addresses."""

import re

from app.detection.base import Match

# (?<!...) means "only start at the beginning of a word", which keeps very long text fast.
EMAIL = re.compile(r"(?<![\w.%+-])[\w.%+-]+@(?:[\w-]+\.)+[A-Za-z]{2,}")


def find(text: str) -> list[Match]:
    return [Match("EMAIL", *found.span(), 0.95, "email_shape") for found in EMAIL.finditer(text)]
