"""
Generator node to generate the response with the LLM.
"""

from typing import Any

from loguru import logger

from src.config import get_config
from src.rag.state import RAGState
from src.services.llm.base import LLMBase


class GeneratorNode:
    """Node to generate the final response."""

    def __init__(self, llm_client: LLMBase) -> None:
        """
        Initialize the generator.

        Args:
            llm_client: LLM client
        """
        self.llm_client = llm_client
        self.config = get_config()

        self.system_prompt = self.config.get("rag.prompts.system")
        self.user_template = self.config.get("rag.prompts.user_template")
        self.temperature = self.config.get("llm.temperature", 0.7)
        self.max_tokens = self.config.get("llm.max_tokens", 2000)

        logger.info(f"GeneratorNode initialized (model={llm_client.get_model_name()})")

    def __call__(self, state: RAGState) -> dict[str, Any]:
        """
        Generate the response.

        Args:
            state: Graph state

        Returns:
            State update
        """
        query = state["query"]
        relevant = state.get("relevant_chunks", [])

        if not relevant:
            logger.warning("No relevant chunks, generating fallback")
            return self._generate_fallback()

        logger.info(f"Generator: generating response with {len(relevant)} chunks")

        try:
            # Build the context
            context = self._build_context(relevant)

            # Build the messages
            user_content = self.user_template.format(query=query, context=context)

            messages = [
                {"role": "system", "content": self.system_prompt},
                {"role": "user", "content": user_content},
            ]

            # Generate with the LLM
            answer = self.llm_client.generate(
                messages, temperature=self.temperature, max_tokens=self.max_tokens
            )

            # Extract sources
            sources = self._extract_sources(relevant)

            logger.info(f"✓ Response generated ({len(answer)} chars)")
            return {"answer": answer, "sources": sources}

        except Exception as e:
            error_msg = f"Generation error: {e}"
            logger.error(error_msg)
            return {
                "answer": "Sorry, an error occurred while generating the response.",
                "sources": [],
                "error": error_msg,
            }

    def _build_context(self, chunks: list[tuple]) -> str:
        """
        Build the context from chunks.

        Args:
            chunks: List of (text, score, metadata)

        Returns:
            Formatted context
        """
        context_parts = []

        for i, (text, _, metadata) in enumerate(chunks, 1):
            title = metadata.get("title", "Untitled")
            url = metadata.get("url", "")
            context_parts.append(f"[{i}] {title} ({url})\n{text}")

        return "\n\n".join(context_parts)

    def _extract_sources(self, chunks: list[tuple]) -> list[dict[str, Any]]:
        """
        Extract unique sources.

        Args:
            chunks: List of (text, score, metadata)

        Returns:
            List of sources
        """
        seen_urls = set()
        sources = []

        for _, score, metadata in chunks:
            url = metadata.get("url")
            if url and url not in seen_urls:
                seen_urls.add(url)
                sources.append(
                    {"title": metadata.get("title", "Untitled"), "url": url, "score": score}
                )

        return sources

    def _generate_fallback(self) -> dict[str, Any]:
        """
        Generate a fallback response.

        Returns:
            State update
        """
        answer = (
            "I didn't find any relevant information in the indexed documents "
            "to answer this question. Could you rephrase or ask a "
            "different question?"
        )

        return {"answer": answer, "sources": []}
