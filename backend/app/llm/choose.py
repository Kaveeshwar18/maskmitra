"""Picks the AI that .env asks for."""

import os
from functools import lru_cache

from app.llm.base import LLM, LLMError
from app.llm.groq import GroqLLM
from app.llm.mock import MockLLM


@lru_cache  # build it once, then reuse it
def get_llm() -> LLM:
    """Return the AI named by LLM_PROVIDER, or the built-in reply if nothing is set."""
    provider = os.environ.get("LLM_PROVIDER") or "mock"
    if provider == "mock":
        return MockLLM()
    if provider == "groq":
        api_key = os.environ.get("LLM_API_KEY")
        if not api_key:
            raise LLMError("LLM_PROVIDER is groq, but LLM_API_KEY is empty. Add your key to .env.")
        return GroqLLM(api_key)
    raise LLMError("LLM_PROVIDER in .env must be mock or groq.")
