"""Reading .env, and choosing the AI."""

import os
from pathlib import Path

import pytest

from app.core.settings import load_env_file
from app.llm.base import LLMError
from app.llm.choose import get_llm
from app.llm.groq import GroqLLM
from app.llm.mock import MockLLM

choose = get_llm.__wrapped__  # the same function, without the memory of earlier calls


def test_env_file_is_read(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(os, "environ", {"ALREADY_SET": "keep me"})
    file = tmp_path / ".env"
    file.write_text('# a comment=ignored\n\nPLAIN=one\nQUOTED = "two=2"\nALREADY_SET=replaced\n')
    load_env_file(file)
    assert os.environ == {"ALREADY_SET": "keep me", "PLAIN": "one", "QUOTED": "two=2"}


def test_a_missing_env_file_is_fine(tmp_path: Path) -> None:
    load_env_file(tmp_path / "nothing-here")


def test_the_fake_ai_is_the_default(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LLM_PROVIDER", "")
    assert isinstance(choose(), MockLLM)


def test_groq_is_used_when_asked_for(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LLM_PROVIDER", "groq")
    monkeypatch.setenv("LLM_API_KEY", "test-key")
    assert isinstance(choose(), GroqLLM)


def test_groq_without_a_key_says_what_is_missing(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LLM_PROVIDER", "groq")
    monkeypatch.setenv("LLM_API_KEY", "")
    with pytest.raises(LLMError, match="LLM_API_KEY is empty"):
        choose()


def test_a_wrong_provider_is_not_repeated(monkeypatch: pytest.MonkeyPatch) -> None:
    # Someone may paste their key into the wrong line, so the message must not show the value.
    monkeypatch.setenv("LLM_PROVIDER", "gsk_pasted_into_the_wrong_line")
    with pytest.raises(LLMError, match="must be mock or groq") as caught:
        choose()
    assert "gsk_" not in str(caught.value)
