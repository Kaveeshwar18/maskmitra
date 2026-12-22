"""Limits that stop one caller from overloading the app or guessing passwords."""

from collections import Counter
from threading import Lock
from time import time

from fastapi import HTTPException

MAX_MESSAGE_LENGTH = 5000


class RateLimit:
    """Allows each caller a fixed number of requests in a period of some minutes."""

    def __init__(self, requests: int, minutes: int = 1) -> None:
        self.requests = requests
        self.minutes = minutes
        self.period = 0
        # shortcut: counts live in this process, move them to the database for several servers
        self.counts: Counter[object] = Counter()
        self.lock = Lock()

    def check(self, caller: object) -> None:
        """Count this request, and refuse it if the caller has used up this period."""
        period = int(time() // (self.minutes * 60))
        with self.lock:  # requests run at the same time, and none may be missed in the count
            if period != self.period:
                self.period = period
                self.counts.clear()
            self.counts[caller] += 1
            too_many = self.counts[caller] > self.requests
        if too_many:
            wait = "a minute" if self.minutes == 1 else f"{self.minutes} minutes"
            raise HTTPException(429, f"Too many requests. Please wait {wait} and try again.")
