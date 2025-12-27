"""
LLM client for OpenAI.
"""

from loguru import logger
from openai import OpenAI

from src.config import get_config
from src.services.llm.base import LLMBase
from src.utils.exceptions import LLMError


class OpenAIClient(LLMBase):
    """Client for OpenAI."""

    def __init__(self, api_key: str | None = None, model: str | None = None) -> None:
        """
        Initializes the OpenAI client.

        Args:
            api_key: OpenAI API key (None = from config)
            model: Model name (None = from config)
        """
        self.config = get_config()
        api_key = api_key or self.config.get("llm.openai.api_key")
        self.model = model or self.config.get("llm.openai.model")
        self.timeout = self.config.get("llm.openai.timeout", 60)

        if not api_key:
            raise LLMError("OpenAI API key missing")

        self.client = OpenAI(api_key=api_key, timeout=self.timeout)
        logger.info(f"OpenAI client initialized, model: {self.model}")

    def generate(
        self,
        messages: list[dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 2000,
        stream: bool = False,
    ) -> str:
        """
        Generates a response with OpenAI.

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
            logger.debug(f"OpenAI request: {len(messages)} messages, stream={stream}")

            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                stream=stream,
            )

            if stream:
                # Streaming mode: return a generator
                def stream_generator():
                    for chunk in response:
                        if chunk.choices[0].delta.content:
                            yield chunk.choices[0].delta.content

                return stream_generator()
            else:
                # Normal mode
                answer = response.choices[0].message.content
                logger.debug(f"OpenAI response: {len(answer)} chars")
                return answer

        except Exception as e:
            error_msg = f"OpenAI error: {e}"
            logger.error(error_msg)
            raise LLMError(error_msg) from e

    def test_connection(self) -> bool:
        """
        Tests the connection to OpenAI.

        Returns:
            True if connected, False otherwise
        """
        try:
            # Simple test with a short message
            _ = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": "Hi"}],
                max_tokens=5,
            )

            logger.info("✓ OpenAI connected")
            return True

        except Exception as e:
            logger.error(f"OpenAI connection failed: {e}")
            return False

    def get_model_name(self) -> str:
        """
        Returns the model name.

        Returns:
            Model name
        """
        return self.model
