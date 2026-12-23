"""Creates the settings file .env with two random secrets: python3 make_env.py"""

import secrets
from pathlib import Path

FOLDER = Path(__file__).resolve().parent


def main() -> None:
    target = FOLDER / ".env"
    if target.exists():
        print("There already is a .env file. Nothing was changed.")
        return
    text = (FOLDER / ".env.example").read_text()
    for name in ("POSTGRES_PASSWORD", "ENCRYPTION_KEY"):
        text = text.replace(f"\n{name}=\n", f"\n{name}={secrets.token_urlsafe(32)}\n")
    target.touch(mode=0o600)  # only you can read it
    target.write_text(text)
    print("Created .env with two random secrets.")


if __name__ == "__main__":
    main()
