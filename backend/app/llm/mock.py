"""The built-in reply for tests and demos. It needs no key and no internet."""

from app.llm.base import Message


class MockLLM:
    """Repeats your message, so you can watch the labels turn back into real values."""

    def reply(self, messages: list[Message]) -> str:
        return f"Demo reply. You wrote: {messages[-1]['content']}"
