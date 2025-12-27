"""
Web scraping module for extracting main content from pages.
"""

import time
from dataclasses import dataclass
from typing import Any

import requests
from bs4 import BeautifulSoup
from trafilatura import extract

from src.config import get_config
from src.utils.logger import logger


@dataclass
class ScrapedPage:
    """Represents a scraped web page."""

    url: str
    title: str
    content: str
    metadata: dict[str, Any]
    success: bool
    error: str | None = None

    def __str__(self) -> str:
        status = "✓" if self.success else "✗"
        return f"[{status}] {self.title} - {len(self.content)} chars"


class WebScraper:
    """Scraper for extracting content from web pages."""

    def __init__(self) -> None:
        """Initializes the scraper."""
        self.config = get_config()
        self.timeout = self.config.get("scraping.timeout", 10)
        self.max_retries = self.config.get("scraping.max_retries", 2)
        self.user_agent = self.config.get(
            "scraping.user_agent",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        )
        self.delay = self.config.get("scraping.delay_between_requests", 0.5)

    def scrape_url(self, url: str) -> ScrapedPage:
        """
        Scrapes a URL and extracts its content.

        Args:
            url: URL to scrape

        Returns:
            ScrapedPage with extracted content
        """
        logger.info(f"Scraping: {url}")

        for attempt in range(self.max_retries + 1):
            try:
                # Fetch the HTML
                html = self._fetch_html(url)

                # Extract content with trafilatura
                content = extract(
                    html,
                    include_comments=False,
                    include_tables=True,
                    no_fallback=False,
                )

                if content and len(content.strip()) > 100:
                    # Successful extraction
                    title = self._extract_title(html)
                    metadata = self._extract_metadata(html, url)

                    logger.info(f"✓ Scraped {url}: {len(content)} chars")

                    return ScrapedPage(
                        url=url,
                        title=title,
                        content=content,
                        metadata=metadata,
                        success=True,
                    )

                # Fallback avec BeautifulSoup
                logger.warning(f"Trafilatura failed for {url}, trying BeautifulSoup")
                content = self._extract_with_beautifulsoup(html)

                if content and len(content.strip()) > 100:
                    title = self._extract_title(html)
                    metadata = self._extract_metadata(html, url)

                    logger.info(f"✓ Scraped {url} with BeautifulSoup: {len(content)} chars")

                    return ScrapedPage(
                        url=url,
                        title=title,
                        content=content,
                        metadata=metadata,
                        success=True,
                    )

                # Content too short or empty
                error_msg = "Extracted content too short or empty"
                logger.warning(f"✗ {url}: {error_msg}")

                return ScrapedPage(
                    url=url,
                    title=self._extract_title(html),
                    content="",
                    metadata={},
                    success=False,
                    error=error_msg,
                )

            except requests.Timeout:
                error_msg = f"Timeout after {self.timeout}s"
                logger.warning(f"Attempt {attempt + 1}/{self.max_retries + 1}: {url} - {error_msg}")

                if attempt < self.max_retries:
                    time.sleep(1)
                    continue

                return ScrapedPage(
                    url=url, title="", content="", metadata={}, success=False, error=error_msg
                )

            except requests.RequestException as e:
                error_msg = f"Network error: {str(e)}"
                logger.error(f"✗ {url}: {error_msg}")

                return ScrapedPage(
                    url=url, title="", content="", metadata={}, success=False, error=error_msg
                )

            except Exception as e:
                error_msg = f"Unexpected error: {str(e)}"
                logger.error(f"✗ {url}: {error_msg}")

                return ScrapedPage(
                    url=url, title="", content="", metadata={}, success=False, error=error_msg
                )

        # Should never reach here
        return ScrapedPage(
            url=url,
            title="",
            content="",
            metadata={},
            success=False,
            error="Max retries exceeded",
        )

    def _fetch_html(self, url: str) -> str:
        """
        Fetches the HTML from a URL.

        Args:
            url: URL to fetch

        Returns:
            HTML of the page

        Raises:
            requests.RequestException: In case of network error
        """
        headers = {"User-Agent": self.user_agent}

        response = requests.get(url, headers=headers, timeout=self.timeout)
        response.raise_for_status()

        return response.text

    def _extract_title(self, html: str) -> str:
        """
        Extracts the page title from HTML.

        Args:
            html: HTML of the page

        Returns:
            Page title or "No title"
        """
        try:
            soup = BeautifulSoup(html, "html.parser")
            title_tag = soup.find("title")

            if title_tag and title_tag.string:
                return title_tag.string.strip()

            # Search for h1 as fallback
            h1_tag = soup.find("h1")
            if h1_tag and h1_tag.string:
                return h1_tag.string.strip()

            return "No title"

        except Exception as e:
            logger.warning(f"Error extracting title: {e}")
            return "No title"

    def _extract_metadata(self, html: str, url: str) -> dict[str, Any]:
        """
        Extracts metadata from the page.

        Args:
            html: HTML of the page
            url: URL of the page

        Returns:
            Dictionary of metadata
        """
        metadata = {"url": url, "scraped_at": time.time()}

        try:
            soup = BeautifulSoup(html, "html.parser")

            # Description
            meta_desc = soup.find("meta", attrs={"name": "description"})
            if meta_desc and meta_desc.get("content"):
                metadata["description"] = meta_desc["content"]

            # Author
            meta_author = soup.find("meta", attrs={"name": "author"})
            if meta_author and meta_author.get("content"):
                metadata["author"] = meta_author["content"]

            # Publication date
            meta_date = soup.find("meta", attrs={"property": "article:published_time"})
            if meta_date and meta_date.get("content"):
                metadata["published_date"] = meta_date["content"]

        except Exception as e:
            logger.warning(f"Error extracting metadata: {e}")

        return metadata

    def _extract_with_beautifulsoup(self, html: str) -> str:
        """
        Extracts content with BeautifulSoup (fallback).

        Args:
            html: HTML of the page

        Returns:
            Extracted content
        """
        try:
            soup = BeautifulSoup(html, "html.parser")

            # Remove scripts, styles, etc.
            for tag in soup(["script", "style", "nav", "header", "footer", "aside"]):
                tag.decompose()

            # Extract the text
            text = soup.get_text(separator="\n", strip=True)

            # Clean multiple empty lines
            lines = [line for line in text.split("\n") if line.strip()]
            content = "\n".join(lines)

            return content

        except Exception as e:
            logger.error(f"BeautifulSoup extraction error: {e}")
            return ""

    def scrape_multiple(self, urls: list[str]) -> list[ScrapedPage]:
        """
        Scrapes multiple URLs sequentially.

        Args:
            urls: List of URLs to scrape

        Returns:
            List of ScrapedPage
        """
        results = []

        for i, url in enumerate(urls):
            logger.info(f"Scraping {i + 1}/{len(urls)}: {url}")

            result = self.scrape_url(url)
            results.append(result)

            # Delay between requests
            if i < len(urls) - 1:
                time.sleep(self.delay)

        # Summary log
        success_count = sum(1 for r in results if r.success)
        logger.info(f"Scraping complete: {success_count}/{len(urls)} successful")

        return results
