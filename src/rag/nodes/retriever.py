"""
Retriever node for similarity search.
"""

from typing import Any

from loguru import logger

from src.config import get_config
from src.indexer.indexer import Indexer
from src.rag.state import RAGState


class RetrieverNode:
    """Node to retrieve relevant chunks."""

    def __init__(self, indexer: Indexer) -> None:
        """
        Initialize the retriever.

        Args:
            indexer: Indexer containing the documents
        """
        self.indexer = indexer
        self.config = get_config()
        self.top_k = self.config.get("rag.top_k_retrieval", 10)

        logger.info(f"RetrieverNode initialized (top_k={self.top_k})")

    def __call__(self, state: RAGState) -> dict[str, Any]:
        """
        Retrieve relevant chunks.

        Args:
            state: Graph state

        Returns:
            State update
        """
        query = state["query"]
        logger.info(f"Retriever: searching for '{query}' (top_k={self.top_k})")

        try:
            # Search in the index
            retrieved = self.indexer.search(query, top_k=self.top_k)

            if not retrieved:
                logger.warning("No chunks found")
                return {"retrieved_chunks": [], "error": "No documents found"}

            logger.info(f"✓ {len(retrieved)} chunks retrieved")
            return {"retrieved_chunks": retrieved}

        except Exception as e:
            error_msg = f"Retrieval error: {e}"
            logger.error(error_msg)
            return {"retrieved_chunks": [], "error": error_msg}
