"""
LLM client for Anthropic (Claude).
"""

from anthropic import Anthropic
from loguru import logger

from src.config import get_config
from src.services.llm.base import LLMBase
from src.utils.exceptions import LLMError


class AnthropicClient(LLMBase):
    """Client for Anthropic (Claude)."""

    def __init__(self, api_key: str | None = None, model: str | None = None) -> None:
        """
        Initializes the Anthropic client.

        Args:
            api_key: Anthropic API key (None = from config)
            model: Model name (None = from config)
        """
        self.config = get_config()
        api_key = api_key or self.config.get("llm.anthropic.api_key")
        self.model = model or self.config.get("llm.anthropic.model")
        self.timeout = self.config.get("llm.anthropic.timeout", 60)

        if not api_key:
            raise LLMError("Anthropic API key missing")

        self.client = Anthropic(api_key=api_key, timeout=self.timeout)
        logger.info(f"Anthropic client initialized, model: {self.model}")

    def generate(
        self,
        messages: list[dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 2000,
        stream: bool = False,
    ) -> str:
        """
        Generates a response with Anthropic.

        Args:
            messages: List of messages
            temperature: Temperature
            max_tokens: Maximum number of tokens
            stream: If True, returns a chunk generator

        Returns:
            Generated response (str) or generator if stream=True

        Raises:
            LLMError: If generation fails
        """
        try:
            # Separate system message from other messages
            system_message = None
            conversation_messages = []

            for msg in messages:
                if msg.get("role") == "system":
                    system_message = msg.get("content")
                else:
                    conversation_messages.append(msg)

            logger.debug(
                f"Anthropic request: {len(conversation_messages)} messages, stream={stream}"
            )

            # Anthropic API call
            kwargs = {
                "model": self.model,
                "messages": conversation_messages,
                "temperature": temperature,
                "max_tokens": max_tokens,
                "stream": stream,
            }

            if system_message:
                kwargs["system"] = system_message

            response = self.client.messages.create(**kwargs)

            if stream:
                # Streaming mode: return a generator
                def stream_generator():
                    for event in response:
                        if event.type == "content_block_delta":
                            if hasattr(event.delta, "text"):
                                yield event.delta.text

                return stream_generator()
            else:
                # Normal mode
                answer = response.content[0].text
                logger.debug(f"Anthropic response: {len(answer)} chars")
                return answer

        except Exception as e:
            error_msg = f"Anthropic error: {e}"
            logger.error(error_msg)
            raise LLMError(error_msg)  # noqa: B904

    def test_connection(self) -> bool:
        """
        Tests the connection to Anthropic.

        Returns:
            True if connected, False otherwise
        """
        try:
            # Simple test
            _ = self.client.messages.create(
                model=self.model,
                messages=[{"role": "user", "content": "Hi"}],
                max_tokens=5,
            )

            logger.info("✓ Anthropic connected")
            return True

        except Exception as e:
            logger.error(f"Anthropic connection failed: {e}")
            return False

    def get_model_name(self) -> str:
        """
        Returns the model name.

        Returns:
            Model name
        """
        return self.model
