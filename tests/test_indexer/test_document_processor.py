"""
Tests pour le document processor.
"""

from src.indexer.document_processor import DocumentChunk, DocumentProcessor


class TestDocumentChunk:
    """Tests pour la classe DocumentChunk."""

    def test_create_chunk(self):
        """Test la création d'un DocumentChunk."""
        chunk = DocumentChunk(
            content="Test content",
            metadata={"url": "https://example.com"},
            chunk_id=0,
        )

        assert chunk.content == "Test content"
        assert chunk.metadata["url"] == "https://example.com"
        assert chunk.chunk_id == 0

    def test_chunk_str(self):
        """Test la représentation string d'un chunk."""
        chunk = DocumentChunk(
            content="A" * 100,
            metadata={},
            chunk_id=5,
        )

        str_repr = str(chunk)
        assert "Chunk 5" in str_repr
        assert "100 chars" in str_repr


class TestDocumentProcessor:
    """Tests pour la classe DocumentProcessor."""

    def test_processor_initialization(self):
        """Test l'initialisation du processor."""
        processor = DocumentProcessor()

        assert processor.chunk_size > 0
        assert processor.chunk_overlap >= 0
        assert processor.chunk_overlap < processor.chunk_size

    def test_clean_content(self):
        """Test le nettoyage du contenu."""
        processor = DocumentProcessor()

        # Espaces multiples
        text = "Hello    world"
        cleaned = processor.clean_content(text)
        assert cleaned == "Hello world"

        # Lignes vides multiples
        text = "Line 1\n\n\n\nLine 2"
        cleaned = processor.clean_content(text)
        assert "Line 1\n\nLine 2" in cleaned

        # Caractères de contrôle
        text = "Hello\x00\x01World"
        cleaned = processor.clean_content(text)
        assert "\x00" not in cleaned
        assert "HelloWorld" in cleaned

    def test_process_document_simple(self):
        """Test le traitement d'un document simple."""
        processor = DocumentProcessor()
        processor.chunk_size = 100
        processor.chunk_overlap = 20

        content = "A" * 250  # Texte de 250 caractères
        metadata = {"url": "https://example.com"}

        chunks = processor.process_document(content, metadata)

        assert len(chunks) > 0
        assert all(isinstance(chunk, DocumentChunk) for chunk in chunks)
        assert all(chunk.metadata["url"] == "https://example.com" for chunk in chunks)

    def test_process_document_with_sentences(self):
        """Test le chunking avec des phrases."""
        processor = DocumentProcessor()
        processor.chunk_size = 50
        processor.chunk_overlap = 10

        content = "First sentence. Second sentence. Third sentence. Fourth sentence."
        metadata = {}

        chunks = processor.process_document(content, metadata)

        assert len(chunks) > 0
        # Vérifier que les chunks se terminent par des ponctuations quand possible
        for chunk in chunks[:-1]:  # Tous sauf le dernier
            if len(chunk.content) > processor.chunk_size // 2:
                # Si assez long, devrait se terminer par une ponctuation
                assert chunk.content[-1] in ".!?"

    def test_process_document_too_short(self):
        """Test qu'un document trop court retourne une liste vide."""
        processor = DocumentProcessor()

        content = "Short"
        metadata = {}

        chunks = processor.process_document(content, metadata)

        assert len(chunks) == 0

    def test_process_document_empty(self):
        """Test qu'un document vide retourne une liste vide."""
        processor = DocumentProcessor()

        content = ""
        metadata = {}

        chunks = processor.process_document(content, metadata)

        assert len(chunks) == 0

    def test_chunk_overlap(self):
        """Test que l'overlap fonctionne correctement."""
        processor = DocumentProcessor()
        processor.chunk_size = 100
        processor.chunk_overlap = 20

        content = "A" * 200
        metadata = {}

        chunks = processor.process_document(content, metadata)

        assert len(chunks) >= 2

        # Vérifier l'overlap entre les chunks
        if len(chunks) >= 2:
            chunk1_end = chunks[0].metadata["end_char"]
            chunk2_start = chunks[1].metadata["start_char"]

            # Le deuxième chunk devrait commencer avant la fin du premier
            assert chunk2_start < chunk1_end

    def test_process_multiple_documents(self):
        """Test le traitement de plusieurs documents."""
        processor = DocumentProcessor()

        documents = [
            ("Content 1 " * 50, {"url": "https://example1.com"}),
            ("Content 2 " * 50, {"url": "https://example2.com"}),
            ("Content 3 " * 50, {"url": "https://example3.com"}),
        ]

        all_chunks = processor.process_multiple_documents(documents)

        assert len(all_chunks) > 0

        # Vérifier que les chunks de différents documents sont présents
        urls = {chunk.metadata["url"] for chunk in all_chunks}
        assert len(urls) == 3

        # Vérifier que doc_index est présent
        assert all("doc_index" in chunk.metadata for chunk in all_chunks)

    def test_get_chunk_stats(self):
        """Test le calcul des statistiques."""
        processor = DocumentProcessor()

        chunks = [
            DocumentChunk(content="A" * 100, metadata={}, chunk_id=0),
            DocumentChunk(content="B" * 200, metadata={}, chunk_id=1),
            DocumentChunk(content="C" * 150, metadata={}, chunk_id=2),
        ]

        stats = processor.get_chunk_stats(chunks)

        assert stats["total_chunks"] == 3
        assert stats["min_length"] == 100
        assert stats["max_length"] == 200
        assert stats["total_chars"] == 450
        assert stats["avg_length"] == 150

    def test_get_chunk_stats_empty(self):
        """Test les statistiques sur une liste vide."""
        processor = DocumentProcessor()

        stats = processor.get_chunk_stats([])

        assert stats["total_chunks"] == 0
        assert stats["avg_length"] == 0

    def test_chunk_metadata_preservation(self):
        """Test que les métadonnées sont bien préservées."""
        processor = DocumentProcessor()

        metadata = {
            "url": "https://example.com",
            "title": "Test Page",
            "author": "John Doe",
        }

        content = "Content " * 100
        chunks = processor.process_document(content, metadata)

        # Vérifier que toutes les métadonnées originales sont présentes
        for chunk in chunks:
            assert chunk.metadata["url"] == "https://example.com"
            assert chunk.metadata["title"] == "Test Page"
            assert chunk.metadata["author"] == "John Doe"
            assert "chunk_id" in chunk.metadata
            assert "start_char" in chunk.metadata
            assert "end_char" in chunk.metadata
