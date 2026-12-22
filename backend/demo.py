"""Try the masking in the terminal: python demo.py"""

from app.masking.mask import MaskingError, mask, restore
from app.masking.vault import Vault


def show(text: str, vault: Vault) -> None:
    try:
        masked, matches = mask(text, vault)
    except MaskingError as error:
        print(error)
        return
    found = [f"{m.data_type} ({m.confidence}, {m.detector})" for m in matches]
    print("AI sees   :", masked)
    print("Found     :", ", ".join(found) or "nothing")
    print("You get   :", restore(masked, vault))


def main() -> None:
    vault = Vault()  # one conversation, so labels carry over from line to line
    print("Type a message, using fake data only. Press Enter on an empty line to stop.")
    try:
        while text := input("\nYou type  : "):
            show(text, vault)
    except (EOFError, KeyboardInterrupt):
        print()


if __name__ == "__main__":
    main()
