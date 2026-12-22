"""The one socket that every AI plugs into."""

from typing import Literal, Protocol, TypedDict

SYSTEM_PROMPT = """You are a helpful assistant.

Private data in the messages was replaced with labels, such as [PHONE_1] or [EMAIL_2]. Each label
stands for one real value. The user will see the real value wherever you write its label.

- When you refer to such a value, write its label exactly as it appears, with the square brackets.
- Never change, shorten or translate a label, and never make up a new one.
- Never guess the value behind a label, and never ask for it.
- [REMOVED_PASSWORD] and [REMOVED_API_KEY] mark secrets that were deleted. Do not ask for them.

Answer in plain text without Markdown, because the page shows your reply as plain text."""


class Message(TypedDict):
    role: Literal["user", "assistant"]
    content: str  # masked text only


class LLMError(Exception):
    """The AI gave no answer. We write this text ourselves, so it is safe to log."""


class LLM(Protocol):
    """Anything with this one method can be the AI."""

    def reply(self, messages: list[Message]) -> str:
        """Answer the last message. The earlier ones come before it, oldest first."""
        ...
