"""Limits that stop one caller from overloading the app."""

from collections import Counter
from time import time

from fastapi import HTTPException, Request

MAX_MESSAGE_LENGTH = 5000


class RateLimit:
    """Allows each caller a fixed number of requests per minute. Use it with Depends()."""

    def __init__(self, per_minute: int) -> None:
        self.per_minute = per_minute
        self.minute = 0
        # shortcut: counts live in this process, move them to the database for several servers
        self.counts: Counter[str] = Counter()

    # "async" makes the requests take turns here, so none of them is missed in the count.
    async def __call__(self, request: Request) -> None:
        minute = int(time() // 60)
        if minute != self.minute:
            self.minute = minute
            self.counts.clear()

        # There are no users until Phase 5, so callers are told apart by network address.
        caller = request.client.host if request.client else "unknown"
        self.counts[caller] += 1
        if self.counts[caller] > self.per_minute:
            raise HTTPException(429, "Too many requests. Please wait a minute and try again.")
