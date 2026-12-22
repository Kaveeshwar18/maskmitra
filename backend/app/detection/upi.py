"""Finds UPI IDs, such as name@okaxis."""

import re

from app.detection.base import Match

# The end check allows "name@okaxis." at the end of a sentence but rejects "name@okaxis.com",
# which is an email address.
UPI_ID = re.compile(r"(?<![\w.%+-])[\w.%+-]{2,}@[A-Za-z][A-Za-z0-9]+(?!\.?[A-Za-z0-9])")


def find(text: str) -> list[Match]:
    return [Match("UPI", *found.span(), 0.95, "upi_shape") for found in UPI_ID.finditer(text)]
