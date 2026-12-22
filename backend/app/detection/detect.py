"""Runs every detector and decides which matches to keep."""

import re
from collections.abc import Iterable
from dataclasses import replace

from app.detection import (
    aadhaar,
    api_key,
    email_address,
    ifsc,
    names,
    pan,
    password,
    phone,
    typed_label,
    upi,
)
from app.detection.base import SEPARATORS, Match

DETECTORS = (
    aadhaar.find,
    pan.find,
    phone.find,
    email_address.find,
    upi.find,
    ifsc.find,
    api_key.find,
    password.find,
    typed_label.find,
    names.find,
)

FOUR_OR_MORE = re.compile(rf"[A-Za-z0-9](?:{SEPARATORS}[A-Za-z0-9]){{3,}}")


def detect(text: str, known: Iterable[Match] = ()) -> list[Match]:
    """Find all private data, in reading order. known are names from earlier in the chat."""
    matches = [*known, *(match for find in DETECTORS for match in find(text))]
    winners = drop_overlaps(text, matches)
    return sorted(winners + find_leftovers(text, matches, winners), key=lambda m: m.start)


def drop_overlaps(text: str, matches: list[Match]) -> list[Match]:
    """Where matches overlap, keep the most confident one, or the longest if they tie."""

    def strength(match: Match) -> tuple[bool, float, int, int]:
        # The fixed rules always win over the model. Otherwise a password could be taken for a
        # name, and be stored, although passwords must be removed for good.
        by_rule = match.detector not in (names.DETECTOR, names.KNOWN)
        # Only letters and digits count as length. Otherwise a wide gap between two phone
        # numbers makes a wrong match across the gap look longer than either number.
        length = sum(character.isalnum() for character in text[match.start : match.end])
        return by_rule, match.confidence, length, -match.start

    kept: list[Match] = []
    taken: set[int] = set()  # positions in the text that a kept match already covers
    for match in sorted(matches, key=strength, reverse=True):
        positions = range(match.start, match.end)
        if taken.isdisjoint(positions):
            kept.append(match)
            taken.update(positions)
    return kept


def find_leftovers(text: str, matches: list[Match], winners: list[Match]) -> list[Match]:
    """Find parts of a losing match that stick out past the winner. They stay hidden too.

    In "98765 43210@ybl" the UPI ID "43210@ybl" wins, but "98765" is half of a phone number.
    """
    visible = list(text)
    for winner in winners:
        visible[winner.start : winner.end] = "\n" * (winner.end - winner.start)
    leftovers = [
        replace(match, start=match.start + part.start(), end=match.start + part.end())
        for match in matches
        for part in FOUR_OR_MORE.finditer("".join(visible[match.start : match.end]))
    ]
    return drop_overlaps(text, leftovers)
