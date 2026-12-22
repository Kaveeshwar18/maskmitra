"""Runs before the tests."""

import os
from collections.abc import Iterator

# Tests must never call a real AI, whatever .env says. This has to come before importing the app.
os.environ["LLM_PROVIDER"] = "mock"

import pytest

from app.api import chat, mask
from app.main import app


@pytest.fixture(autouse=True)
def clean_start() -> Iterator[None]:
    """Every test starts with a fresh request count and the normal fake AI."""
    chat.limit.counts.clear()
    mask.limit.counts.clear()
    yield
    app.dependency_overrides.clear()
