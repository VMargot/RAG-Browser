"""
Tests pour le client DuckDuckGo.
"""

from unittest.mock import MagicMock, patch

import pytest

from src.search.duckduckgo_client import DuckDuckGoClient, SearchResult
from src.utils.exceptions import SearchError


class TestSearchResult:
    """Tests pour la classe SearchResult."""

    def test_create_search_result(self):
        """Test la création d'un SearchResult."""
        result = SearchResult(
            title="Test Title", url="https://example.com", description="Test description"
        )

        assert result.title == "Test Title"
        assert result.url == "https://example.com"
        assert result.description == "Test description"

    def test_search_result_str(self):
        """Test la représentation string d'un SearchResult."""
        result = SearchResult(
            title="Test",
            url="https://example.com",
            description="A" * 150,  # Description longue
        )

        str_repr = str(result)
        assert "Test" in str_repr
        assert "https://example.com" in str_repr
        assert len(str_repr.split("\n")[2]) <= 103  # Description tronquée


class TestDuckDuckGoClient:
    """Tests pour la classe DuckDuckGoClient."""

    def test_client_initialization(self):
        """Test l'initialisation du client."""
        client = DuckDuckGoClient()

        assert client.max_results > 0
        assert client.timeout > 0
        assert client.region is not None

    def test_search_empty_query(self):
        """Test qu'une requête vide lève une exception."""
        client = DuckDuckGoClient()

        with pytest.raises(SearchError, match="ne peut pas être vide"):
            client.search("")

        with pytest.raises(SearchError, match="ne peut pas être vide"):
            client.search("   ")

    @patch("src.search.duckduckgo_client.DDGS")
    def test_search_success(self, mock_ddgs_class):
        """Test une recherche réussie."""
        # Mock des résultats DuckDuckGo
        mock_results = [
            {
                "title": "Result 1",
                "href": "https://example1.com",
                "body": "Description 1",
            },
            {
                "title": "Result 2",
                "href": "https://example2.com",
                "body": "Description 2",
            },
        ]

        # Configurer le mock
        mock_ddgs_instance = MagicMock()
        mock_ddgs_instance.text.return_value = iter(mock_results)
        mock_ddgs_class.return_value.__enter__.return_value = mock_ddgs_instance

        client = DuckDuckGoClient()
        results = client.search("test query")

        assert len(results) == 2
        assert results[0].title == "Result 1"
        assert results[0].url == "https://example1.com"
        assert results[1].title == "Result 2"

    @patch("src.search.duckduckgo_client.DDGS")
    def test_search_with_max_results(self, mock_ddgs_class):
        """Test une recherche avec limite de résultats."""
        mock_results = [
            {"title": f"Result {i}", "href": f"https://example{i}.com", "body": f"Desc {i}"}
            for i in range(5)
        ]

        mock_ddgs_instance = MagicMock()
        mock_ddgs_instance.text.return_value = iter(mock_results)
        mock_ddgs_class.return_value.__enter__.return_value = mock_ddgs_instance

        client = DuckDuckGoClient()
        client.search("test", max_results=5)

        # Vérifier que max_results a été passé
        mock_ddgs_instance.text.assert_called_once()
        call_kwargs = mock_ddgs_instance.text.call_args[1]
        assert call_kwargs["max_results"] == 5

    @patch("src.search.duckduckgo_client.DDGS")
    def test_search_handles_missing_fields(self, mock_ddgs_class):
        """Test que le client gère les champs manquants."""
        mock_results = [
            {"title": "Result 1"},  # href et body manquants
            {"href": "https://example.com"},  # title et body manquants
        ]

        mock_ddgs_instance = MagicMock()
        mock_ddgs_instance.text.return_value = iter(mock_results)
        mock_ddgs_class.return_value.__enter__.return_value = mock_ddgs_instance

        client = DuckDuckGoClient()
        results = client.search("test")

        assert len(results) == 2
        assert results[0].title == "Result 1"
        assert results[0].url == ""  # Valeur par défaut
        assert results[1].title == "Sans titre"  # Valeur par défaut

    @patch("src.search.duckduckgo_client.DDGS")
    def test_search_error(self, mock_ddgs_class):
        """Test la gestion d'erreur lors de la recherche."""
        # Simuler une erreur
        mock_ddgs_class.return_value.__enter__.side_effect = Exception("Network error")

        client = DuckDuckGoClient()

        with pytest.raises(SearchError, match="Erreur lors de la recherche"):
            client.search("test")

    @patch("src.search.duckduckgo_client.DDGS")
    def test_search_raw(self, mock_ddgs_class):
        """Test la méthode search_raw."""
        mock_results = [
            {"title": "Result 1", "href": "https://example1.com", "body": "Description 1"}
        ]

        mock_ddgs_instance = MagicMock()
        mock_ddgs_instance.text.return_value = iter(mock_results)
        mock_ddgs_class.return_value.__enter__.return_value = mock_ddgs_instance

        client = DuckDuckGoClient()
        results = client.search_raw("test")

        assert len(results) == 1
        assert results[0] == mock_results[0]
        assert isinstance(results[0], dict)
