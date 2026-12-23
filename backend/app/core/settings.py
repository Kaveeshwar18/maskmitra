"""Reads settings from the .env file in the project folder. See .env.example."""

import os
from pathlib import Path

ENV_FILE = Path(__file__).resolve().parents[3] / ".env"


class SettingsError(Exception):
    """The app cannot start like this. The text says what to do, and never shows a secret."""


def load_env_file(path: Path = ENV_FILE) -> None:
    """Copy the NAME=value lines into the environment. Values already set there win."""
    if not path.exists():
        return
    for line in path.read_text().splitlines():
        name, equals_sign, value = line.partition("=")
        if equals_sign and not line.lstrip().startswith("#"):
            os.environ.setdefault(name.strip(), value.strip().strip("\"'"))


def is_local() -> bool:
    """True only on your own computer. If the setting is forgotten, the safe choice counts."""
    return os.environ.get("LOCAL_DEVELOPMENT") == "yes"


def required(name: str) -> str:
    """Return a setting that the app cannot work without."""
    value = os.environ.get(name)
    if not value:
        raise SettingsError(f"{name} is empty. Fill it in in the .env file, see .env.example.")
    return value
