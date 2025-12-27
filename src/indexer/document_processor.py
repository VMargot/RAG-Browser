"""
Document processing module: cleaning and chunking.
"""

import re
from dataclasses import dataclass
from typing import Any

from src.config import get_config
from src.utils.logger import logger


@dataclass
class DocumentChunk:
    """Represents a document chunk."""

    content: str
    metadata: dict[str, Any]
    chunk_id: str

    def __str__(self) -> str:
        return f"Chunk {self.chunk_id}: {len(self.content)} chars"


class DocumentProcessor:
    """Processor for cleaning and chunking documents."""

    def __init__(self) -> None:
        """Initializes the processor."""
        self.config = get_config()
        self.chunk_size = self.config.get("rag.chunk_size", 1000)
        self.chunk_overlap = self.config.get("rag.chunk_overlap", 200)

    def clean_content(self, content: str) -> str:
        """
        Cleans raw text.

        Args:
            content: text to clean

        Returns:
            cleaned text
        """
        if not content:
            return ""

        # Remove multiple empty lines
        content = re.sub(r"\n\s*\n\s*\n+", "\n\n", content)

        # Remove multiple spaces
        content = re.sub(r"[ \t]+", " ", content)

        # Remove spaces at start/end of lines
        lines = [line.strip() for line in content.split("\n")]
        content = "\n".join(lines)

        # Remove control characters (except \n and \t)
        content = re.sub(r"[\x00-\x08\x0b-\x0c\x0e-\x1f\x7f-\x9f]", "", content)

        return content.strip()

    def split_into_chunks(
        self, content: str, metadata: dict[str, Any] | None = None
    ) -> list[DocumentChunk]:
        """
        Splits text into chunks with overlap.

        Args:
            content: text to split
            metadata: Metadata to associate with chunks

        Returns:
            List of DocumentChunk
        """
        if not content:
            return []

        metadata = metadata or {}

        # Clean first
        content = self.clean_content(content)

        if len(content) == 0:
            return []

        # Split into sentences to preserve meaning
        sentences = self._split_into_sentences(content)

        chunks = []
        current_chunk = []
        current_length = 0
        chunk_index = 0

        for sentence in sentences:
            sentence_length = len(sentence)

            # If adding this sentence exceeds max size
            if current_length + sentence_length > self.chunk_size and current_chunk:
                # Create the chunk
                chunk_content = " ".join(current_chunk)
                chunk = DocumentChunk(
                    content=chunk_content,
                    metadata={
                        **metadata,
                        "chunk_index": chunk_index,
                        "chunk_size": len(chunk_content),
                    },
                    chunk_id=f"{metadata.get('url', 'doc')}_{chunk_index}",
                )
                chunks.append(chunk)
                chunk_index += 1

                # Calculate overlap
                overlap_content = (
                    chunk_content[-self.chunk_overlap :] if self.chunk_overlap > 0 else ""
                )
                overlap_sentences = self._split_into_sentences(overlap_content)

                # Start new chunk with overlap
                current_chunk = overlap_sentences
                current_length = sum(len(s) for s in current_chunk)

            # Add sentence to current chunk
            current_chunk.append(sentence)
            current_length += sentence_length

        # Add last chunk if content remains
        if current_chunk:
            chunk_content = " ".join(current_chunk)
            chunk = DocumentChunk(
                content=chunk_content,
                metadata={
                    **metadata,
                    "chunk_index": chunk_index,
                    "chunk_size": len(chunk_content),
                },
                chunk_id=f"{metadata.get('url', 'doc')}_{chunk_index}",
            )
            chunks.append(chunk)

        logger.debug(f"Content découpé en {len(chunks)} chunks")
        return chunks

    def _split_into_sentences(self, content: str) -> list[str]:
        """
        Découpe le texte en phrases.

        Args:
            content: texte à découper

        Returns:
            Liste de phrases
        """
        # Pattern pour détecter les fins de phrases
        sentence_pattern = r"(?<!\w\.\w.)(?<![A-Z][a-z]\.)(?<=\.|\?|\!)\s+"

        sentences = re.split(sentence_pattern, content)

        # Nettoyer et filtrer les phrases vides
        sentences = [s.strip() for s in sentences if s.strip()]

        return sentences

    def process_document(
        self, content: str, metadata: dict[str, Any] | None = None
    ) -> list[DocumentChunk]:
        """
        Traite un document complet : nettoyage + chunking.

        Args:
            content: texte du document
            metadata: Métadonnées du document

        Returns:
            Liste de DocumentChunk
        """
        logger.info(f"Traitement document: {len(content)} chars")

        # Nettoyer
        cleaned_content = self.clean_content(content)

        if not cleaned_content:
            logger.warning("Document vide après nettoyage")
            return []

        # Découper en chunks
        chunks = self.split_into_chunks(cleaned_content, metadata)

        moyenne = sum(len(c.content) for c in chunks) // len(chunks) if chunks else 0
        logger.info(f"Document traité: {len(chunks)} chunks, " f"moyenne {moyenne} chars/chunk")

        return chunks

    def process_multiple_documents(
        self, documents: list[tuple[str, dict[str, Any]]]
    ) -> list[DocumentChunk]:
        """
        Traite plusieurs documents.

        Args:
            documents: Liste de tuples (content, metadata)

        Returns:
            Liste de tous les chunks
        """
        all_chunks = []

        for i, (content, metadata) in enumerate(documents):
            logger.debug(f"Traitement document {i + 1}/{len(documents)}")
            chunks = self.process_document(content, metadata)
            all_chunks.extend(chunks)

        logger.info(f"Total: {len(all_chunks)} chunks de {len(documents)} documents")
        return all_chunks

    def get_chunk_stats(self, chunks: list[DocumentChunk]) -> dict[str, Any]:
        """
        Calcule des statistiques sur les chunks.

        Args:
            chunks: Liste de chunks

        Returns:
            dictionnaire de statistiques
        """
        if not chunks:
            return {
                "total_chunks": 0,
                "total_chars": 0,
                "avg_chunk_size": 0,
                "min_chunk_size": 0,
                "max_chunk_size": 0,
            }

        chunk_sizes = [len(chunk.content) for chunk in chunks]

        return {
            "total_chunks": len(chunks),
            "total_chars": sum(chunk_sizes),
            "avg_chunk_size": sum(chunk_sizes) // len(chunks),
            "min_chunk_size": min(chunk_sizes),
            "max_chunk_size": max(chunk_sizes),
        }
