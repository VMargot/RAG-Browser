"""
Tests pour le module de scraping web.
"""

from unittest.mock import MagicMock, patch

import requests

from src.search.web_scraper import ScrapedPage, WebScraper


class TestScrapedPage:
    """Tests pour la classe ScrapedPage."""

    def test_create_scraped_page(self):
        """Test la création d'un ScrapedPage."""
        page = ScrapedPage(
            url="https://example.com",
            title="Test Page",
            content="Test content",
            metadata={"author": "John"},
            success=True,
        )

        assert page.url == "https://example.com"
        assert page.title == "Test Page"
        assert page.content == "Test content"
        assert page.success is True
        assert page.error is None

    def test_scraped_page_str(self):
        """Test la représentation string d'un ScrapedPage."""
        page = ScrapedPage(
            url="https://example.com",
            title="Test",
            content="A" * 500,
            metadata={},
            success=True,
        )

        str_repr = str(page)
        assert "✓" in str_repr
        assert "Test" in str_repr
        assert "500 chars" in str_repr

    def test_scraped_page_failed(self):
        """Test un ScrapedPage en échec."""
        page = ScrapedPage(
            url="https://example.com",
            title="",
            content="",
            metadata={},
            success=False,
            error="Timeout",
        )

        assert page.success is False
        assert page.error == "Timeout"
        assert "✗" in str(page)


class TestWebScraper:
    """Tests pour la classe WebScraper."""

    def test_scraper_initialization(self):
        """Test l'initialisation du scraper."""
        scraper = WebScraper()

        assert scraper.timeout > 0
        assert scraper.max_retries >= 0
        assert scraper.user_agent is not None

    @patch("src.search.web_scraper.requests.get")
    @patch("src.search.web_scraper.extract")
    def test_scrape_url_success(self, mock_extract, mock_get):
        """Test un scraping réussi."""
        # Mock de la réponse HTTP
        mock_response = MagicMock()
        mock_response.text = (
            "<html><head><title>Test</title></head><body>Content here</body></html>"
        )
        mock_response.raise_for_status = MagicMock()
        mock_get.return_value = mock_response

        # Mock de trafilatura
        mock_extract.return_value = "Extracted content from the page" * 10  # > 100 chars

        scraper = WebScraper()
        result = scraper.scrape_url("https://example.com")

        assert result.success is True
        assert len(result.content) > 100
        assert result.title == "Test"
        assert result.url == "https://example.com"

    @patch("src.search.web_scraper.requests.get")
    def test_scrape_url_timeout(self, mock_get):
        """Test la gestion du timeout."""
        mock_get.side_effect = requests.Timeout()

        scraper = WebScraper()
        result = scraper.scrape_url("https://example.com")

        assert result.success is False
        assert "Timeout" in result.error

    @patch("src.search.web_scraper.requests.get")
    def test_scrape_url_network_error(self, mock_get):
        """Test la gestion d'erreur réseau."""
        mock_get.side_effect = requests.RequestException("Network error")

        scraper = WebScraper()
        result = scraper.scrape_url("https://example.com")

        assert result.success is False
        assert "réseau" in result.error.lower()

    @patch("src.search.web_scraper.requests.get")
    @patch("src.search.web_scraper.extract")
    def test_scrape_url_fallback_beautifulsoup(self, mock_extract, mock_get):
        """Test le fallback vers BeautifulSoup."""
        # Mock de la réponse HTTP
        html_content = """
        <html>
            <head><title>Test Page</title></head>
            <body>
                <h1>Main Title</h1>
                <p>This is a paragraph with enough content to be valid.</p>
                <p>Another paragraph to make sure we have more than 100 characters.</p>
                <script>console.log('should be removed');</script>
            </body>
        </html>
        """
        mock_response = MagicMock()
        mock_response.text = html_content
        mock_response.raise_for_status = MagicMock()
        mock_get.return_value = mock_response

        # Trafilatura retourne None (échec)
        mock_extract.return_value = None

        scraper = WebScraper()
        result = scraper.scrape_url("https://example.com")

        assert result.success is True
        assert len(result.content) > 100
        assert "Main Title" in result.content or "paragraph" in result.content
        assert "console.log" not in result.content  # Script supprimé

    @patch("src.search.web_scraper.requests.get")
    @patch("src.search.web_scraper.extract")
    def test_extract_title(self, mock_extract, mock_get):
        """Test l'extraction du titre."""
        html_with_title = "<html><head><title>My Title</title></head><body>Content</body></html>"
        mock_response = MagicMock()
        mock_response.text = html_with_title
        mock_response.raise_for_status = MagicMock()
        mock_get.return_value = mock_response
        mock_extract.return_value = "Content" * 50

        scraper = WebScraper()
        result = scraper.scrape_url("https://example.com")

        assert result.title == "My Title"

    @patch("src.search.web_scraper.requests.get")
    @patch("src.search.web_scraper.extract")
    def test_extract_metadata(self, mock_extract, mock_get):
        """Test l'extraction des métadonnées."""
        html_with_meta = """
        <html>
            <head>
                <title>Test</title>
                <meta name="description" content="Test description">
                <meta name="author" content="John Doe">
            </head>
            <body>Content</body>
        </html>
        """
        mock_response = MagicMock()
        mock_response.text = html_with_meta
        mock_response.raise_for_status = MagicMock()
        mock_get.return_value = mock_response
        mock_extract.return_value = "Content" * 50

        scraper = WebScraper()
        result = scraper.scrape_url("https://example.com")

        assert "description" in result.metadata
        assert result.metadata["description"] == "Test description"
        assert "author" in result.metadata
        assert result.metadata["author"] == "John Doe"

    @patch("src.search.web_scraper.requests.get")
    @patch("src.search.web_scraper.extract")
    def test_scrape_multiple(self, mock_extract, mock_get):
        """Test le scraping de plusieurs URLs."""
        mock_response = MagicMock()
        mock_response.text = "<html><head><title>Test</title></head><body>Content</body></html>"
        mock_response.raise_for_status = MagicMock()
        mock_get.return_value = mock_response
        mock_extract.return_value = "Extracted content" * 10

        scraper = WebScraper()
        scraper.delay = 0  # Pas de délai pour les tests

        urls = ["https://example1.com", "https://example2.com", "https://example3.com"]
        results = scraper.scrape_multiple(urls)

        assert len(results) == 3
        assert all(isinstance(r, ScrapedPage) for r in results)
        assert mock_get.call_count == 3

    @patch("src.search.web_scraper.requests.get")
    @patch("src.search.web_scraper.extract")
    def test_user_agent_header(self, mock_extract, mock_get):
        """Test que le User-Agent est bien envoyé."""
        mock_response = MagicMock()
        mock_response.text = "<html><body>Content</body></html>"
        mock_response.raise_for_status = MagicMock()
        mock_get.return_value = mock_response
        mock_extract.return_value = "Content" * 50

        scraper = WebScraper()
        scraper.scrape_url("https://example.com")

        # Vérifier que User-Agent a été passé
        call_args = mock_get.call_args
        assert "headers" in call_args.kwargs
        assert "User-Agent" in call_args.kwargs["headers"]
