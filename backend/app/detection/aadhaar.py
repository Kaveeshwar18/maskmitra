"""Finds Aadhaar numbers: 12 digits, where the last digit is a checksum of the others."""

import re

from app.detection.base import SEPARATORS, Match, word_is_nearby

# The (?=...) lets candidates overlap, so a stray "2024" in front cannot hide the real number.
# A + in front means a phone number.
TWELVE_DIGITS = re.compile(rf"(?<![0-9+])(?=([0-9](?:{SEPARATORS}[0-9]){{11}})(?![0-9]))")

# Cards print it as 4-4-4. Any other spacing could be a list of small numbers, or the end of
# one phone number and the start of the next, so it only counts near the word Aadhaar.
USUAL_SPACING = re.compile(rf"[0-9]{{4}}{SEPARATORS}[0-9]{{4}}{SEPARATORS}[0-9]{{4}}")

# Aadhaar, Aadhar, Adhar, Adhaar, Addhar, Aadahr and so on, but not the name Adarsh.
AADHAAR_WORD = re.compile(r"(?<![a-z])a+d+h*a+h?r(?:card)?(?![a-z])|आधार", re.IGNORECASE)

# Standard Verhoeff tables: https://en.wikipedia.org/wiki/Verhoeff_algorithm
MULTIPLY = (
    (0, 1, 2, 3, 4, 5, 6, 7, 8, 9),
    (1, 2, 3, 4, 0, 6, 7, 8, 9, 5),
    (2, 3, 4, 0, 1, 7, 8, 9, 5, 6),
    (3, 4, 0, 1, 2, 8, 9, 5, 6, 7),
    (4, 0, 1, 2, 3, 9, 5, 6, 7, 8),
    (5, 9, 8, 7, 6, 0, 4, 3, 2, 1),
    (6, 5, 9, 8, 7, 1, 0, 4, 3, 2),
    (7, 6, 5, 9, 8, 2, 1, 0, 4, 3),
    (8, 7, 6, 5, 9, 3, 2, 1, 0, 4),
    (9, 8, 7, 6, 5, 4, 3, 2, 1, 0),
)
PERMUTE = (
    (0, 1, 2, 3, 4, 5, 6, 7, 8, 9),
    (1, 5, 7, 6, 2, 8, 3, 0, 9, 4),
    (5, 8, 0, 3, 7, 9, 6, 1, 4, 2),
    (8, 9, 1, 6, 0, 4, 3, 5, 2, 7),
    (9, 4, 5, 3, 1, 2, 6, 8, 7, 0),
    (4, 2, 8, 6, 5, 7, 3, 9, 0, 1),
    (2, 7, 9, 3, 8, 0, 6, 4, 1, 5),
    (7, 0, 4, 6, 9, 1, 3, 2, 5, 8),
)


def passes_verhoeff(digits: str) -> bool:
    """Verhoeff catches any one wrong digit and any two neighbouring digits swapped."""
    check = 0
    for position, digit in enumerate(reversed(digits)):
        check = MULTIPLY[check][PERMUTE[position % 8][int(digit)]]
    return check == 0


def find(text: str) -> list[Match]:
    matches = []
    for found in TWELVE_DIGITS.finditer(text):
        start, end = found.span(1)
        digits = re.sub(r"[^0-9]", "", found[1])
        looks_right = digits[0] >= "2" and passes_verhoeff(digits)
        if looks_right and USUAL_SPACING.fullmatch(found[1]):
            matches.append(Match("AADHAAR", start, end, 0.95, "aadhaar_checksum"))
        elif word_is_nearby(AADHAAR_WORD, text, start, end):
            # A typing mistake breaks the checksum but can still expose someone.
            matches.append(Match("AADHAAR", start, end, 0.8, "aadhaar_nearby_word"))
    return matches
