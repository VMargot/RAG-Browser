"""
LLM client for Ollama (local).
"""

import requests
from loguru import logger

from src.config import get_config
from src.services.llm.base import LLMBase
from src.utils.exceptions import LLMError


class OllamaClient(LLMBase):
    """Client for Ollama (local LLM)."""

    def __init__(self, base_url: str | None = None, model: str | None = None) -> None:
        """
        Initializes the Ollama client.

        Args:
            base_url: Ollama base URL (None = from config)
            model: Model name (None = from config)
        """
        self.config = get_config()
        self.base_url = base_url or self.config.get("llm.ollama.base_url")
        self.model = model or self.config.get("llm.ollama.model")
        self.timeout = self.config.get("llm.ollama.timeout", 60)

        logger.info(f"Ollama client initialized: {self.base_url}, model: {self.model}")

    def generate(
        self,
        messages: list[dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 2000,
        stream: bool = False,
    ) -> str:
        """
        Generates a response with Ollama.

        Args:
            messages: list of messages
            temperature: Temperature
            max_tokens: Maximum number of tokens
            stream: If True, returns a generator

        Returns:
            Generated response or generator if stream=True

        Raises:
            LLMError: If generation fails
        """
        try:
            # Ollama format: convert messages to prompt
            prompt = self._messages_to_prompt(messages)

            url = f"{self.base_url}/api/generate"
            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": stream,
                "options": {
                    "temperature": temperature,
                    "num_predict": max_tokens,
                },
            }

            logger.debug(f"Ollama request: {len(prompt)} chars, stream={stream}")

            if stream:
                # Streaming mode
                return self._generate_stream(url, payload)
            else:
                # Normal mode
                response = requests.post(url, json=payload, timeout=self.timeout)
                response.raise_for_status()

                result = response.json()
                answer = result.get("response", "")

                logger.debug(f"Ollama response: {len(answer)} chars")
                return answer

        except requests.Timeout as e:
            error_msg = f"Timeout during Ollama request (>{self.timeout}s)"
            logger.error(error_msg)
            raise LLMError(error_msg) from e

        except requests.RequestException as e:
            error_msg = f"Ollama network error: {e}"
            logger.error(error_msg)
            raise LLMError(error_msg) from e

        except Exception as e:
            error_msg = f"Ollama error: {e}"
            logger.error(error_msg)
            raise LLMError(error_msg) from e

    def _generate_stream(self, url: str, payload: dict):
        """
        Generates a streaming response.

        Args:
            url: API URL
            payload: Request data

        Yields:
            Text chunks
        """
        import json

        try:
            # For streaming, timeout = time to establish connection only
            # No global timeout because generation can be long
            response = requests.post(
                url,
                json=payload,
                timeout=(10, None),  # (connect timeout, read timeout)
                stream=True,
            )
            response.raise_for_status()

            for line in response.iter_lines():
                if line:
                    try:
                        data = json.loads(line)
                        if "response" in data:
                            yield data["response"]
                    except json.JSONDecodeError:
                        logger.warning(f"Invalid JSON line ignored: {line}")
                        continue

        except Exception as e:
            error_msg = f"Ollama streaming error: {e}"
            logger.error(error_msg)
            raise LLMError(error_msg) from e

    def _messages_to_prompt(self, messages: list[dict[str, str]]) -> str:
        """
        Converts a list of messages to a prompt for Ollama.

        Args:
            messages: list of messages

        Returns:
            Formatted prompt
        """
        prompt_parts = []

        for message in messages:
            role = message.get("role", "user")
            content = message.get("content", "")

            if role == "system":
                prompt_parts.append(f"System: {content}")
            elif role == "user":
                prompt_parts.append(f"User: {content}")
            elif role == "assistant":
                prompt_parts.append(f"Assistant: {content}")

        prompt_parts.append("Assistant:")
        return "\n\n".join(prompt_parts)

    def test_connection(self) -> bool:
        """
        Tests the connection to Ollama.

        Returns:
            True if connected, False otherwise
        """
        try:
            url = f"{self.base_url}/api/tags"
            response = requests.get(url, timeout=5)
            response.raise_for_status()

            models = response.json().get("models", [])
            model_names = [m.get("name") for m in models]

            if self.model in model_names:
                logger.info(f"✓ Ollama connected, model {self.model} available")
                return True
            else:
                logger.warning(f"Model {self.model} not found. Available: {model_names}")
                return False

        except Exception as e:
            logger.error(f"Ollama connection failed: {e}")
            return False

    def get_model_name(self) -> str:
        """
        Returns the model name.

        Returns:
            Model name
        """
        return self.model
