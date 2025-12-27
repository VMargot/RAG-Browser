"""
Shared state for the RAG graph.
"""

from typing import Any, TypedDict


class RAGState(TypedDict):
    """Shared state between the nodes of the RAG graph."""

    # Input
    query: str

    # Retrieval
    retrieved_chunks: list[tuple] | None  # [(text, score, metadata), ...]

    # Reranking
    reranked_chunks: list[tuple] | None

    # Grading
    relevant_chunks: list[tuple] | None

    # Generation
    answer: str | None
    sources: list[dict[str, Any]] | None
    # Metadata
    error: str | None
