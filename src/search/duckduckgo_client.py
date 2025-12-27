"""
Client for performing searches via DuckDuckGo.
"""

from dataclasses import dataclass
from typing import Any

from duckduckgo_search import DDGS

from src.config import get_config
from src.utils.exceptions import SearchError
from src.utils.logger import logger


@dataclass
class SearchResult:
    """Represents a search result."""

    title: str
    url: str
    description: str

    def __str__(self) -> str:
        return f"{self.title}\n{self.url}\n{self.description[:100]}..."


class DuckDuckGoClient:
    """Client for performing DuckDuckGo searches."""

    def __init__(self) -> None:
        """Initializes the DuckDuckGo client."""
        self.config = get_config()
        self.max_results = self.config.get("search.max_results", 20)
        self.timeout = self.config.get("search.timeout", 10)
        self.region = self.config.get("search.region", "wt-wt")
        self.safe_search = self.config.get("search.safe_search", "moderate")

    def search(self, query: str, max_results: int | None = None) -> list[SearchResult]:
        """
        Performs a search on DuckDuckGo.

        Args:
            query: Search term
            max_results: Maximum number of results (uses default config if None)

        Returns:
            list of SearchResult

        Raises:
            SearchError: If the search fails
        """
        if not query or not query.strip():
            raise SearchError("Search query cannot be empty")

        num_results = max_results or self.max_results
        logger.info(f"DuckDuckGo search: '{query}' (max {num_results} results)")

        try:
            with DDGS() as ddgs:
                results = list(
                    ddgs.text(
                        keywords=query,
                        region=self.region,
                        safesearch=self.safe_search,
                        max_results=num_results,
                    )
                )

            logger.info(f"Found {len(results)} results for '{query}'")

            # Convert to SearchResult
            search_results = []
            for result in results:
                try:
                    search_result = SearchResult(
                        title=result.get("title", "No title"),
                        url=result.get("href", ""),
                        description=result.get("body", "No description available"),
                    )
                    search_results.append(search_result)
                except Exception as e:
                    logger.warning(f"Error parsing a result: {e}")
                    continue

            return search_results

        except Exception as e:
            error_msg = f"Error during DuckDuckGo search: {e}"
            logger.error(error_msg)
            raise SearchError(error_msg) from e

    def search_raw(self, query: str, max_results: int | None = None) -> list[dict[str, Any]]:
        """
        Performs a search and returns raw results.

        Args:
            query: Search term
            max_results: Maximum number of results

        Returns:
            list of raw dictionaries from DuckDuckGo

        Raises:
            SearchError: If the search fails
        """
        if not query or not query.strip():
            raise SearchError("Search query cannot be empty")

        num_results = max_results or self.max_results

        try:
            with DDGS() as ddgs:
                results = list(
                    ddgs.text(
                        keywords=query,
                        region=self.region,
                        safesearch=self.safe_search,
                        max_results=num_results,
                    )
                )
            return results

        except Exception as e:
            error_msg = f"Error during DuckDuckGo search: {e}"
            logger.error(error_msg)
            raise SearchError(error_msg) from e
