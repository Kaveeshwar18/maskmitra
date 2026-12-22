"""Finds PAN numbers: 5 letters, 4 digits, 1 letter."""

import re

from app.detection.base import SEPARATORS, Match, word_is_nearby

# Digits may touch it, because a GST number has the owner's PAN inside: 27ABCPE1234F1Z5
PAN_SHAPE = re.compile(
    rf"(?<![A-Za-z])[A-Za-z]{{5}}{SEPARATORS}[0-9]{{4}}{SEPARATORS}[A-Za-z](?![A-Za-z])"
)
PAN_WORD = re.compile(r"(?<![a-z])pan(?![a-z])", re.IGNORECASE)

# The 4th letter of a real PAN says who holds it, such as P for a person or C for a company.
HOLDER_TYPES = "ABCFGHJLPT"


def find(text: str) -> list[Match]:
    matches = []
    for found in PAN_SHAPE.finditer(text):
        has_gaps = len(found[0]) > 10
        # "since 2019 I" has the same shape, so gaps are only trusted near the word PAN.
        if has_gaps and not word_is_nearby(PAN_WORD, text, *found.span()):
            continue
        confidence = 0.95 if found[0][3].upper() in HOLDER_TYPES else 0.8
        matches.append(Match("PAN", *found.span(), confidence, "pan_shape"))
    return matches
