"""Finds text the user typed that looks like one of our labels, such as [PAN_1].

It is not private data. It gets a label of its own, [TEXT_1], so that restoring brings back
exactly what the user typed. Left alone, it would be swapped for the stored PAN.
"""

import re

from app.detection.base import Match

LABEL = re.compile(r"\[[A-Z]+_[0-9]+\]")


def find(text: str) -> list[Match]:
    return [Match("TEXT", *found.span(), 0.95, "typed_label") for found in LABEL.finditer(text)]
