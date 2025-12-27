"""
Reranker node to sort chunks by relevance.
"""

from typing import Any

from loguru import logger

from src.config import get_config
from src.rag.state import RAGState


class RerankerNode:
    """Node to rerank chunks by score."""

    def __init__(self) -> None:
        """Initialize the reranker."""
        self.config = get_config()
        self.top_k = self.config.get("rag.top_k_rerank", 5)

        logger.info(f"RerankerNode initialized (top_k={self.top_k})")

    def __call__(self, state: RAGState) -> dict[str, Any]:
        """
        Rerank the chunks.

        Args:
            state: Graph state

        Returns:
            State update
        """
        retrieved = state.get("retrieved_chunks", [])

        if not retrieved:
            logger.warning("No chunks to rerank")
            return {"reranked_chunks": []}

        logger.info(f"Reranker: sorting {len(retrieved)} chunks")

        # Chunks are already sorted by descending score from FAISS
        # We simply take the top_k
        reranked = retrieved[: self.top_k]

        logger.info(f"✓ {len(reranked)} chunks kept after reranking")
        return {"reranked_chunks": reranked}
