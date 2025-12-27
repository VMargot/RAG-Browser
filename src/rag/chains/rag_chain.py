"""
RAG chain using LangGraph to orchestrate the pipeline.
"""

from typing import Any

from langgraph.graph import END, StateGraph
from loguru import logger

from src.indexer.indexer import Indexer
from src.rag.nodes import GeneratorNode, GraderNode, RerankerNode, RetrieverNode
from src.rag.state import RAGState
from src.services.llm.base import LLMBase


class RAGChain:
    """RAG chain using LangGraph."""

    def __init__(self, indexer: Indexer, llm_client: LLMBase) -> None:
        """
        Initialize the RAG chain.

        Args:
            indexer: Indexer containing the documents
            llm_client: LLM client
        """
        self.indexer = indexer
        self.llm_client = llm_client

        # Create the nodes
        self.retriever = RetrieverNode(indexer)
        self.reranker = RerankerNode()
        self.grader = GraderNode()
        self.generator = GeneratorNode(llm_client)

        # Build the graph
        self.graph = self._build_graph()

        logger.info("RAGChain initialized with LangGraph")

    def _build_graph(self) -> StateGraph:
        """
        Build the LangGraph graph.

        Returns:
            Compiled graph
        """
        # Create the graph with the state
        workflow = StateGraph(RAGState)

        # Add the nodes
        workflow.add_node("retrieve", self.retriever)
        workflow.add_node("rerank", self.reranker)
        workflow.add_node("grade", self.grader)
        workflow.add_node("generate", self.generator)

        # Define the edges
        workflow.set_entry_point("retrieve")

        # retrieve → rerank
        workflow.add_edge("retrieve", "rerank")

        # rerank → grade
        workflow.add_edge("rerank", "grade")

        # grade → generate
        workflow.add_edge("grade", "generate")

        # generate → END
        workflow.add_edge("generate", END)

        # Compile the graph
        app = workflow.compile()

        logger.info("RAG Graph compiled: retrieve → rerank → grade → generate")
        return app

    def invoke(self, query: str) -> dict[str, Any]:
        """
        Execute the RAG chain.

        Args:
            query: User's question

        Returns:
            Final state with the answer
        """
        logger.info(f"RAGChain.invoke: '{query}'")

        # Initial state
        initial_state: RAGState = {
            "query": query,
            "retrieved_chunks": None,
            "reranked_chunks": None,
            "relevant_chunks": None,
            "answer": None,
            "sources": None,
            "error": None,
        }

        # Execute the graph
        final_state = self.graph.invoke(initial_state)

        logger.info("RAGChain completed")
        return final_state
