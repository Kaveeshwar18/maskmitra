"""Finds Indian mobile numbers: 10 digits starting 6 to 9, with an optional +91 or 0."""

import re

from app.detection.base import SEPARATORS, Match, word_is_nearby

# 91 also counts without the +, because WhatsApp links write it that way: 919876543210
# The (?=...) lets candidates overlap. Without it, digits at the end of the word before could
# use up the start of the real number, and the number would be missed.
MOBILE = re.compile(
    rf"(?<![0-9])(?=((?:(?:\+|00)?91{SEPARATORS}|0{SEPARATORS})?"
    rf"(?P<ten_digits>[6-9](?:{SEPARATORS}[0-9]){{9}}))(?![0-9]))"
)
PHONE_WORD = re.compile(
    r"phone|mobile|call|contact|whatsapp|my number|mera number", re.IGNORECASE
)


def find(text: str) -> list[Match]:
    matches = []
    for found in MOBILE.finditer(text):
        # "78 85 92 67 88" could be a list of marks, so more than 4 pieces need a + or a word
        # such as "call" nearby.
        pieces = re.findall(r"[0-9]+", found["ten_digits"])
        could_be_a_list = len(pieces) > 4 and "+" not in found[1]
        if could_be_a_list and not word_is_nearby(PHONE_WORD, text, *found.span(1)):
            continue
        matches.append(Match("PHONE", *found.span(1), 0.85, "phone_shape"))
    return matches
