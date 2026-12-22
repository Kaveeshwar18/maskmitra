"""Builds random messages from fake private values and checks that nothing leaks.

Random messages found two leaks that the hand-written examples missed: a phone number typed
right after a bank code, and half of a phone number typed as "98765 43210@ybl". Both bugs are
fixed, and this test fails if either one comes back.
"""

import random
import re

from app.api.chat import ChatRequest, chat, limit
from app.db.models import User
from app.detection.aadhaar import passes_verhoeff
from app.llm.base import Message
from app.masking.mask import mask, restore
from app.masking.vault import Vault

SENTENCES = [
    "my number is {}",
    "{} hai mera",
    "please check {}.",
    "call {} 2 times",
    "room 12 {}",
    "id:{}",
    "({})",
]
GAPS = [" ", "  ", ", ", " - ", "\n"]


def make_value(rng: random.Random) -> str:
    """One fake value of a random type, written in a random style."""

    def digits(count: int) -> str:
        return "".join(rng.choices("0123456789", k=count))

    def letters(count: int) -> str:
        return "".join(rng.choices("ABCDEFGHJKLMNPQRSTUVWXYZ", k=count))

    first_eleven = rng.choice("23456789") + digits(10)
    aadhaar = next(first_eleven + d for d in "0123456789" if passes_verhoeff(first_eleven + d))
    phone = rng.choice("6789") + digits(9)
    return rng.choice(
        [
            rng.choice(["", " ", "-"]).join([aadhaar[:4], aadhaar[4:8], aadhaar[8:]]),
            rng.choice(["", "0", "+91 ", "+91-"]) + rng.choice([phone, f"{phone[:5]} {phone[5:]}"]),
            letters(5) + digits(4) + letters(1),
            letters(4) + "0" + digits(6),
            f"{letters(6).lower()}{digits(2)}@example.com",
            rng.choice([f"{phone}@ybl", f"{phone[:5]} {phone[5:]}@ybl"]),
        ]
    )


def make_message(rng: random.Random) -> tuple[str, list[str]]:
    """A random message, and the private values in it."""
    values = [make_value(rng) for _ in range(rng.randint(1, 5))]
    text = "".join(rng.choice(SENTENCES).format(v) + rng.choice(GAPS) for v in values)
    return text, values


def assert_nothing_private_in(masked: str, values: list[str]) -> None:
    for value in values:
        assert value not in masked
    # The sentences have no long numbers, so 5 visible digits in a row are part of a value.
    without_labels = re.sub(r"\[\w+\]", "|", masked)
    assert not re.search(r"[0-9]{5}", re.sub(r"[ -]", "", without_labels)), masked


def test_random_messages_never_leak_and_always_come_back() -> None:
    rng = random.Random(17)  # a fixed seed repeats the same messages; 17 includes both cases
    for _ in range(300):
        text, values = make_message(rng)
        vault = Vault()
        masked, _ = mask(text, vault)
        assert_nothing_private_in(masked, values)
        assert restore(masked, vault) == text


def test_random_chats_never_send_a_private_value_to_the_ai(user: User) -> None:
    class EchoAI:
        """Repeats the last message, and keeps everything it ever received."""

        def __init__(self) -> None:
            self.received: list[str] = []

        def reply(self, messages: list[Message]) -> str:
            self.received += [message["content"] for message in messages]
            return messages[-1]["content"]

    rng = random.Random(3)
    for _ in range(20):
        limit.counts.clear()
        ai, conversation_id, all_values = EchoAI(), None, []
        for _ in range(5):
            text, values = make_message(rng)
            all_values += values
            response = chat(ChatRequest(text=text, conversation_id=conversation_id), user, ai)
            conversation_id = response.conversation_id
            assert response.reply == text
        for received in ai.received:
            assert_nothing_private_in(received, all_values)
