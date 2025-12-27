"""
Custom exceptions for the RAG Browser application.
"""


class RAGBrowserError(Exception):
    """Base exception for the application."""

    pass


# Configuration exceptions
class ConfigurationError(RAGBrowserError):
    """Configuration error."""

    pass


# Search exceptions
class SearchError(RAGBrowserError):
    """Error during web search."""

    pass


class ScrapingError(RAGBrowserError):
    """Error during web page scraping."""

    pass


# RAG exceptions
class EmbeddingError(RAGBrowserError):
    """Error during embedding generation."""

    pass


class VectorStoreError(RAGBrowserError):
    """Error related to vector store."""

    pass


class LLMError(RAGBrowserError):
    """Error during LLM call."""

    pass


class DocumentProcessingError(RAGBrowserError):
    """Error during document processing."""

    pass


# UI exceptions
class UIError(RAGBrowserError):
    """Error related to user interface."""

    pass
