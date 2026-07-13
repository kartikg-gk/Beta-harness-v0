"""02 · context — context management.

Holds the running message history and is responsible for keeping it within
the model's context window (truncation / summarization).
"""


class Context:
    """The running conversation state passed through the loop."""

    def __init__(self, max_messages: int = 200):
        self.messages: list[dict] = []
        self.max_messages = max_messages

    def append(self, message: dict):
        self.messages.append(message)

    def compact(self, conversation: list[dict]) -> list[dict]:
        """Trim conversation to stay within limits."""
        if len(conversation) <= self.max_messages:
            return conversation
        # Keep the first message (task) and the most recent messages
        return [conversation[0]] + conversation[-(self.max_messages - 1):]
