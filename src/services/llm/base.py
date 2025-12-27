"""
Abstract interface for LLM clients.
"""

from abc import ABC, abstractmethod
from collections.abc import Iterator


class LLMBase(ABC):
    """Abstract interface for LLM clients."""

    @abstractmethod
    def generate(
        self,
        messages: list[dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 2000,
        stream: bool = False,
    ) -> str | Iterator[str]:
        """
        Generates a response from messages.

        Args:
            messages: List of messages (format: [{"role": "user", "content": "..."}])
            temperature: Temperature for generation
            max_tokens: Maximum number of tokens
            stream: If True, returns an iterator of chunks, otherwise a complete string

        Returns:
            Generated response (str) or chunk iterator (Iterator[str]) if stream=True
        """
        pass

    @abstractmethod
    def test_connection(self) -> bool:
        """
        Tests the connection to the LLM.

        Returns:
            True if the connection works, False otherwise
        """
        pass

    @abstractmethod
    def get_model_name(self) -> str:
        """
        Returns the name of the model being used.

        Returns:
            Model name
        """
        pass
