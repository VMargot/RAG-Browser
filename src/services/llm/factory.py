"""
Factory to create the right LLM client based on configuration.
"""

from loguru import logger

from src.config import get_config
from src.services.llm.anthropic_client import AnthropicClient
from src.services.llm.base import LLMBase
from src.services.llm.ollama_client import OllamaClient
from src.services.llm.openai_client import OpenAIClient
from src.utils.exceptions import LLMError


def create_llm_client(provider: str | None = None) -> LLMBase:
    """
    Creates an LLM client based on the provider.

    Args:
        provider: Provider name (ollama, openai, anthropic).
                 If None, uses the provider from config.

    Returns:
        LLMBase instance

    Raises:
        LLMError: If the provider is unknown or initialization fails
    """
    config = get_config()

    if provider is None:
        provider = config.get("llm.provider", "ollama")

    provider = provider.lower()
    logger.info(f"Creating LLM client: {provider}")

    try:
        if provider == "ollama":
            return OllamaClient()

        elif provider == "openai":
            return OpenAIClient()

        elif provider == "anthropic":
            return AnthropicClient()

        else:
            raise LLMError(f"Unknown LLM provider: {provider}")

    except Exception as e:
        error_msg = f"Error creating LLM client ({provider}): {e}"
        logger.error(error_msg)
        raise LLMError(error_msg) from e


def test_llm_connection(provider: str | None = None) -> bool:
    """
    Tests the connection to an LLM.

    Args:
        provider: Provider name (None = from config)

    Returns:
        True if the connection works, False otherwise
    """
    try:
        client = create_llm_client(provider)
        return client.test_connection()
    except Exception as e:
        logger.error(f"LLM connection test failed: {e}")
        return False
