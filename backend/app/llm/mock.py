"""A fake AI that needs no key, for tests and demos."""

from app.llm.base import Message


class MockLLM:
    """Repeats your message, so you can watch the labels turn back into real values."""

    def reply(self, messages: list[Message]) -> str:
        count = sum(message["role"] == "user" for message in messages)
        return f"I am the fake AI. This is your message number {count}: {messages[-1]['content']}"
