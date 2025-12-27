"""
Orchestrator for document indexing.
"""

from dataclasses import dataclass

from loguru import logger

from src.indexer.document_processor import DocumentProcessor
from src.search.web_scraper import ScrapedPage
from src.services.embeddings.local_embeddings import LocalEmbeddings
from src.services.vector_store.faiss_store import FAISSVectorStore


@dataclass
class IndexationResult:
    """Indexing result."""

    success: bool
    total_documents: int
    total_chunks: int
    embedding_dim: int
    error: str | None = None


class Indexer:
    """Orchestrator for complete indexing."""

    def __init__(self) -> None:
        """Initializes the indexer."""
        self.document_processor = DocumentProcessor()
        self.embeddings = LocalEmbeddings()
        self.vector_store = FAISSVectorStore(self.embeddings.get_embedding_dim())

        logger.info("Indexer initialized")

    def index_scraped_pages(
        self, pages: list[ScrapedPage], progress_callback=None
    ) -> IndexationResult:
        """
        Indexes a list of scraped pages.

        Args:
            pages: List of ScrapedPage to index
            progress_callback: Callback function(step, current, total, message)

        Returns:
            IndexationResult with statistics
        """
        if not pages:
            logger.warning("No pages to index")
            return IndexationResult(
                success=False,
                total_documents=0,
                total_chunks=0,
                embedding_dim=0,
                error="No pages provided",
            )

        try:
            logger.info(f"Starting indexing of {len(pages)} pages")

            # 1. Process documents (cleaning + chunking)
            if progress_callback:
                progress_callback(0, 0, len(pages), "Cleaning and chunking documents...")

            logger.info("Step 1/3: Processing documents...")
            all_chunks = []

            for i, page in enumerate(pages):
                if not page.success or not page.content:
                    logger.warning(f"Page skipped (scraping failed): {page.url}")
                    continue

                metadata = {
                    "url": page.url,
                    "title": page.title,
                    **page.metadata,
                }

                chunks = self.document_processor.process_document(page.content, metadata)
                all_chunks.extend(chunks)

                if progress_callback:
                    progress_callback(
                        0, i + 1, len(pages), f"Processing: {i + 1}/{len(pages)} pages"
                    )

            if not all_chunks:
                error_msg = "No chunks generated after processing"
                logger.error(error_msg)
                return IndexationResult(
                    success=False,
                    total_documents=len(pages),
                    total_chunks=0,
                    embedding_dim=0,
                    error=error_msg,
                )

            logger.info(f"✓ {len(all_chunks)} chunks generated")

            # 2. Generate embeddings
            if progress_callback:
                progress_callback(1, 0, len(all_chunks), "Generating embeddings...")

            logger.info(f"Step 2/3: Generating embeddings for {len(all_chunks)} chunks...")
            texts = [chunk.content for chunk in all_chunks]
            embeddings = self.embeddings.encode(texts)

            if progress_callback:
                progress_callback(1, len(all_chunks), len(all_chunks), "Embeddings generated")

            logger.info(f"✓ Embeddings generated (shape: {embeddings.shape})")

            # 3. Index in vector store
            if progress_callback:
                progress_callback(2, 0, len(all_chunks), "Indexing in vector database...")

            logger.info("Step 3/3: Indexing in FAISS...")
            metadatas = [chunk.metadata for chunk in all_chunks]
            self.vector_store.add_documents(texts, embeddings, metadatas)

            if progress_callback:
                progress_callback(2, len(all_chunks), len(all_chunks), "Indexing complete")

            logger.info(f"✓ {len(all_chunks)} chunks indexed")

            # Statistics
            stats = self.document_processor.get_chunk_stats(all_chunks)
            logger.info(
                f"Indexing complete: {len(pages)} pages → {len(all_chunks)} chunks "
                f"(avg: {stats['avg_chunk_size']} chars)"
            )

            return IndexationResult(
                success=True,
                total_documents=len(pages),
                total_chunks=len(all_chunks),
                embedding_dim=self.embeddings.get_embedding_dim(),
            )

        except Exception as e:
            error_msg = f"Error during indexing: {e}"
            logger.exception(error_msg)
            return IndexationResult(
                success=False,
                total_documents=len(pages),
                total_chunks=0,
                embedding_dim=0,
                error=error_msg,
            )

    def search(self, query: str, top_k: int = 10) -> list[tuple]:
        """
        Searches in the index.

        Args:
            query: Search query
            top_k: Number of results to return

        Returns:
            List of tuples (text, score, metadata)
        """
        logger.debug(f"Search: '{query}' (top_k={top_k})")

        # Generate query embedding
        query_embedding = self.embeddings.encode_single(query)

        # Search in vector store
        results = self.vector_store.search(query_embedding, k=top_k)

        logger.debug(f"Found {len(results)} results")
        return results

    def clear_index(self) -> None:
        """Clears the entire index."""
        self.vector_store.clear()
        logger.info("Index cleared")

    def get_index_stats(self) -> dict:
        """
        Returns statistics about the index.

        Returns:
            Dictionary of statistics
        """
        return {
            "total_chunks": self.vector_store.get_count(),
            "embedding_dim": self.embeddings.get_embedding_dim(),
            "model_name": self.embeddings.model_name,
        }
