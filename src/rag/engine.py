"""
RAG engine using LangGraph to generate responses.
"""

from dataclasses import dataclass
from typing import Any

from loguru import logger

from src.indexer.indexer import Indexer
from src.rag.chains import RAGChain
from src.services.llm.base import LLMBase


@dataclass
class RAGResult:
    """Result of a RAG query."""

    query: str
    answer: str
    sources: list[dict[str, Any]]
    retrieved_chunks: int
    relevant_chunks: int


class RAGEngine:
    """RAG engine using LangGraph to orchestrate the pipeline."""

    def __init__(self, indexer: Indexer, llm_client: LLMBase) -> None:
        """
        Initialize the RAG engine.

        Args:
            indexer: Indexer containing the documents
            llm_client: LLM client to generate responses
        """
        self.indexer = indexer
        self.llm_client = llm_client

        # Create the RAG chain with LangGraph
        self.chain = RAGChain(indexer, llm_client)

        logger.info("RAG Engine initialized with LangGraph")

    def query(self, question: str) -> RAGResult:
        """
        Generate an answer to a question using RAG with LangGraph.

        Args:
            question: User's question

        Returns:
            RAGResult with the answer and metadata
        """
        logger.info(f"RAG query: {question}")

        # Execute the LangGraph chain
        final_state = self.chain.invoke(question)

        # Extract results
        answer = final_state.get("answer", "")
        sources = final_state.get("sources", [])
        retrieved_chunks = final_state.get("retrieved_chunks", [])
        relevant_chunks = final_state.get("relevant_chunks", [])

        # If error or no answer, use fallback
        if not answer or final_state.get("error"):
            answer = (
                "I didn't find any relevant information in the indexed documents "
                "to answer this question. Could you rephrase or ask a "
                "different question?"
            )
            sources = []
            retrieved_chunks = []
            relevant_chunks = []

        result = RAGResult(
            query=question,
            answer=answer,
            sources=sources,
            retrieved_chunks=len(retrieved_chunks) if retrieved_chunks else 0,
            relevant_chunks=len(relevant_chunks) if relevant_chunks else 0,
        )

        logger.info(
            f"RAG completed: {result.retrieved_chunks} retrieved, "
            f"{result.relevant_chunks} relevant, {len(sources)} sources"
        )

        return result
