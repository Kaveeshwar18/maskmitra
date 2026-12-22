"""What the detectors share."""

import re
from dataclasses import dataclass

# Spaces and dashes people type inside a number, including look-alikes from copied text.
SEPARATORS = r"[ \u00a0\u2000-\u200a\u202f\u2010-\u2015-]{0,3}"

NEARBY = 50  # characters on each side

# Small letter to capital or digit, capital to digit, digit to letter.
# Capital to small is left out, because every normal name like "Galaxy" does that.
KIND_SWITCH = re.compile(r"(?<=[a-z])[A-Z0-9]|(?<=[A-Z])[0-9]|(?<=[0-9])[A-Za-z]")


@dataclass(frozen=True)
class Match:
    """Where private data was found. It never holds the data itself, so it is safe to log.

    Confidence is a hand-picked score, not a measured probability. It decides which match
    wins when two overlap.
    """

    data_type: str
    start: int
    end: int
    confidence: float
    detector: str


def word_is_nearby(words: re.Pattern[str], text: str, start: int, end: int) -> bool:
    """Look for one of the words just before or just after text[start:end]."""
    before = text[max(0, start - NEARBY) : start]
    after = text[end : end + NEARBY]
    return bool(words.search(before) or words.search(after))


def looks_random(value: str) -> bool:
    """Random keys keep switching between small letters, capitals and digits. Names rarely do.

    With 20,000 made-up keys of each kind, needing 3 switches missed at most 6% of
    16-character keys and under 1% of 24-character keys.
    """
    return len(KIND_SWITCH.findall(value)) >= 3
