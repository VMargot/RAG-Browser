"""
Grader node to filter by relevance threshold.
"""

from typing import Any

from loguru import logger

from src.config import get_config
from src.rag.state import RAGState


class GraderNode:
    """Node to filter chunks by relevance threshold."""

    def __init__(self) -> None:
        """Initialize the grader."""
        self.config = get_config()
        self.threshold = self.config.get("rag.relevance_threshold", 0.2)

        logger.info(f"GraderNode initialized (threshold={self.threshold})")

    def __call__(self, state: RAGState) -> dict[str, Any]:
        """
        Filter chunks by relevance.

        Args:
            state: Graph state

        Returns:
            State update
        """
        reranked = state.get("reranked_chunks", [])

        if not reranked:
            logger.warning("No chunks to grade")
            return {"relevant_chunks": [], "error": "No chunks to evaluate"}

        logger.info(f"Grader: filtering {len(reranked)} chunks (threshold={self.threshold})")

        # Filter by score
        relevant = [
            (text, score, meta) for text, score, meta in reranked if score >= self.threshold
        ]

        if not relevant:
            logger.warning(f"No relevant chunks (threshold={self.threshold})")
            return {
                "relevant_chunks": [],
                "error": f"No chunks above threshold {self.threshold}",
            }

        logger.info(f"✓ {len(relevant)} relevant chunks")
        return {"relevant_chunks": relevant}
