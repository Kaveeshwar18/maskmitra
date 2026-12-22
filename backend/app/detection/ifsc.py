"""Finds IFSC bank branch codes: 4 letters, a zero, then 6 letters or digits."""

import re

from app.detection.base import Match

IFSC = re.compile(r"(?<![A-Za-z0-9])[A-Za-z]{4}0[A-Za-z0-9]{6}(?![A-Za-z0-9])")


def find(text: str) -> list[Match]:
    return [Match("IFSC", *found.span(), 0.9, "ifsc_shape") for found in IFSC.finditer(text)]
