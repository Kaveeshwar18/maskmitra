"""Check the marks of the test messages by hand, one message after the other.

From the ml folder:   ../backend/.venv/bin/python evaluate/check_messages.py

It never shows what any system found, so your check stays fair. You can stop and go on later.
"""

import subprocess
import tempfile
from collections.abc import Callable
from pathlib import Path

from messages import MARK, load, problems, save

GOAL = 100  # the messages are in random order, so the first 100 stand for all of them

HELP = """
Is every private part marked with the right type, and nothing else?

  NAME      a person, without titles such as Dr, Mrs or ji
  ADDRESS   has a house, street or village. A city or an area alone is a PLACE
  OTHER     private, but no type of ours: a bank account, a PIN, a date of birth
  and AADHAAR, PAN, PHONE, EMAIL, UPI, IFSC, API_KEY, PASSWORD

  Enter   everything is right
  e       correct the marks, or write a message of your own instead. It opens a small editor:
          make your change, then press Ctrl+X, y and Enter
  b       go back one message
  q       stop, and go on later
"""


def show(message: dict) -> str:
    """The message with its private parts on yellow, each followed by its type."""
    marked = message["message"].replace("~~", "")
    return MARK.sub(lambda mark: f"\033[30;43m{mark[2]}\033[0m\033[2m {mark[1]}\033[0m", marked)


def edit(old: str) -> str:
    """Open the message in nano, a small editor that every Mac and Linux computer has."""
    with tempfile.TemporaryDirectory() as folder:
        file = Path(folder) / "message.txt"
        file.write_text(old)
        subprocess.run(["nano", "-w", str(file)])  # -w keeps long lines in one piece
        return file.read_text().rstrip("\n") or old


def check(
    messages: list[dict],
    ask: Callable[[str], str] = input,
    change: Callable[[str], str] = edit,
    store: Callable[[list[dict]], None] = save,
) -> None:
    number = next((i for i, m in enumerate(messages[:GOAL]) if not m["checked"]), GOAL)
    while number < GOAL:
        message = messages[number]
        print(f"\n\033[1m{number + 1} of {GOAL}\033[0m  ({message['language']}, {message['style']})\n")
        print(show(message))
        answer = ask("\nEnter = right, e = change, b = back, q = stop: ").strip().lower()
        if answer == "q":
            break
        if answer == "b":
            number = max(number - 1, 0)
            continue
        if answer == "e":
            new = change(message["message"])
            if wrong := problems(new):
                print("\nPlease change this again:", "; ".join(wrong))
                continue
            if new != message["message"]:
                message.update(message=new, changed=True)
                store(messages)
                continue  # show it again, so the new marks can be checked too
        elif answer:
            print("Please press Enter, e, b or q.")
            continue
        message["checked"] = True
        store(messages)
        number += 1


def main() -> None:
    messages = load()
    print(HELP)
    try:
        check(messages)
    except (EOFError, KeyboardInterrupt):
        print()
    done = sum(message["checked"] for message in messages)
    changed = sum(message.get("changed", False) for message in messages)
    print(f"\nChecked {done} of {GOAL}, changed {changed}. Everything is saved.")
    if done >= GOAL:
        print("Now run the comparison again:  .venv/bin/python evaluate/compare.py")


if __name__ == "__main__":
    main()
