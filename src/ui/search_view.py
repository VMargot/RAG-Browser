"""
DuckDuckGo search view with results display.
"""

from loguru import logger
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from src.config import get_config
from src.search.duckduckgo_client import DuckDuckGoClient, SearchResult
from src.ui.styles import Styles
from src.ui.widgets.search_result_item import SearchResultItem
from src.utils.exceptions import SearchError


class SearchView(QWidget):
    """Main DuckDuckGo search view."""

    # Signal emitted when user clicks "Continue" with selected URLs
    continue_clicked = Signal(list)  # list[str] of URLs

    def __init__(self, parent=None):
        """
        Initialize the search view.

        Args:
            parent: Parent widget
        """
        super().__init__(parent)
        self.config = get_config()
        self.max_selected = self.config.get("app.max_selected_pages", 5)

        self.search_client = DuckDuckGoClient()
        self.result_widgets: list[SearchResultItem] = []
        self.selected_urls: dict[str, bool] = {}  # url -> is_selected

        self._setup_ui()

    def _setup_ui(self):
        """Configure the user interface."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # Header with logo/title
        title_label = QLabel("🔍 Web Search")
        title_font = QFont()
        title_font.setPointSize(18)
        title_font.setBold(True)
        title_label.setFont(title_font)
        layout.addWidget(title_label)

        # Search tips
        tips_label = QLabel(
            "💡 <b>Tip:</b> DuckDuckGo works better with <b>short keywords</b>.<br>"
            'Example: instead of "What is Python?", try "<b>Python programming</b>"'
        )
        tips_label.setStyleSheet(Styles.get_tips_label_style())
        tips_label.setWordWrap(True)
        layout.addWidget(tips_label)

        # Search area
        search_layout = QHBoxLayout()
        search_layout.setSpacing(10)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(
            "e.g.: Python programming, Machine Learning tutorial..."
        )
        self.search_input.setMinimumHeight(40)
        self.search_input.returnPressed.connect(self._on_search)
        search_font = QFont()
        search_font.setPointSize(11)
        self.search_input.setFont(search_font)
        search_layout.addWidget(self.search_input, stretch=1)

        self.search_button = QPushButton("Search")
        self.search_button.setMinimumHeight(40)
        self.search_button.setMinimumWidth(120)
        self.search_button.clicked.connect(self._on_search)
        self.search_button.setStyleSheet(Styles.get_search_button_style())
        search_layout.addWidget(self.search_button)

        layout.addLayout(search_layout)

        # Status label
        self.status_label = QLabel("")
        status_font = QFont()
        status_font.setPointSize(10)
        self.status_label.setFont(status_font)
        layout.addWidget(self.status_label)

        # Results area with scroll
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        # Container for results
        self.results_container = QWidget()
        self.results_layout = QVBoxLayout(self.results_container)
        self.results_layout.setSpacing(10)
        self.results_layout.setContentsMargins(0, 0, 0, 0)
        self.results_layout.addStretch()

        self.scroll_area.setWidget(self.results_container)
        layout.addWidget(self.scroll_area, stretch=1)

        # "Continue" button
        bottom_layout = QHBoxLayout()
        bottom_layout.setSpacing(10)

        self.selection_label = QLabel("0 page(s) selected")
        selection_font = QFont()
        selection_font.setPointSize(10)
        self.selection_label.setFont(selection_font)
        bottom_layout.addWidget(self.selection_label)

        bottom_layout.addStretch()

        self.continue_button = QPushButton("Continue to Chat →")
        self.continue_button.setMinimumHeight(40)
        self.continue_button.setMinimumWidth(200)
        self.continue_button.setEnabled(False)
        self.continue_button.clicked.connect(self._on_continue)
        self.continue_button.setStyleSheet(Styles.get_continue_button_style())
        bottom_layout.addWidget(self.continue_button)

        layout.addLayout(bottom_layout)

    def _on_search(self):
        """Callback called when user launches a search."""
        query = self.search_input.text().strip()

        if not query:
            QMessageBox.warning(self, "Empty Search", "Please enter a search query.")
            return

        logger.info(f"Launching search: {query}")
        self._clear_results()
        self._update_ui_searching(True)

        try:
            results = self.search_client.search(query)

            # Results validation
            if results is None:
                logger.error("Search returned None")
                QMessageBox.critical(self, "Error", "Unexpected error: invalid search results")
                return

            if not isinstance(results, list):
                logger.error(f"Invalid results type: {type(results)}")
                QMessageBox.critical(self, "Error", f"Invalid results format: {type(results)}")
                return

            self._display_results(results)
            logger.info(f"Displaying {len(results)} results")

        except SearchError as e:
            logger.error(f"Search error: {e}")
            QMessageBox.critical(self, "Search Error", f"Unable to perform search:\n{e}")
            self._update_status(f"Error: {e}", error=True)

        finally:
            self._update_ui_searching(False)

    def _display_results(self, results: list[SearchResult]):
        """
        Display search results.

        Args:
            results: List of results to display
        """
        if not results:
            self._update_status("No results found", error=True)
            return

        self._update_status(f"{len(results)} result(s) found")

        # Remove stretch at the end
        self.results_layout.takeAt(self.results_layout.count() - 1)

        # Add results
        for result in results:
            result_widget = SearchResultItem(result)
            result_widget.selection_changed.connect(self._on_result_selection_changed)
            self.result_widgets.append(result_widget)
            self.results_layout.addWidget(result_widget)

        # Add stretch back
        self.results_layout.addStretch()

    def _clear_results(self):
        """Clear all displayed results."""
        # Remove all result widgets
        for widget in self.result_widgets:
            widget.deleteLater()

        self.result_widgets.clear()
        self.selected_urls.clear()
        self._update_selection_display()

    def _on_result_selection_changed(self, url: str, is_selected: bool):
        """
        Callback called when result selection changes.

        Args:
            url: Result URL
            is_selected: True if selected, False otherwise
        """
        if is_selected:
            # Check we don't exceed limit
            if len(self.selected_urls) >= self.max_selected:
                # Find widget and deselect it
                for widget in self.result_widgets:
                    if widget.result.url == url:
                        widget.set_selected(False)
                        break

                QMessageBox.warning(
                    self,
                    "Limit Reached",
                    f"You can only select {self.max_selected} pages maximum.",
                )
                return

            self.selected_urls[url] = True
        else:
            self.selected_urls.pop(url, None)

        self._update_selection_display()
        logger.debug(f"Selection changed: {len(self.selected_urls)} page(s)")

    def _update_selection_display(self):
        """Update the display of selected pages count."""
        count = len(self.selected_urls)
        self.selection_label.setText(f"{count}/{self.max_selected} page(s) selected")
        self.continue_button.setEnabled(count > 0)

    def _update_status(self, message: str, error: bool = False):
        """
        Update status label.

        Args:
            message: Message to display
            error: True if it's an error message
        """
        color = "red" if error else "green"
        self.status_label.setText(f'<span style="color: {color};">{message}</span>')

    def _update_ui_searching(self, searching: bool):
        """
        Update UI during search.

        Args:
            searching: True if search in progress
        """
        self.search_button.setEnabled(not searching)
        self.search_input.setEnabled(not searching)

        if searching:
            self.search_button.setText("Searching...")
            self._update_status("Search in progress...", error=False)
        else:
            self.search_button.setText("Search")

    def _on_continue(self):
        """Callback called when user clicks Continue."""
        selected = list(self.selected_urls.keys())
        logger.info(f"Continue with {len(selected)} selected pages")

        # Disable button immediately to avoid double clicks
        self.continue_button.setEnabled(False)

        # Launch scraping with progress dialog
        from src.ui.widgets.progress_dialog import ProgressDialog

        dialog = ProgressDialog(urls=selected, parent=self)
        result = dialog.exec()

        if result == ProgressDialog.DialogCode.Accepted:
            scraped_pages = dialog.get_results()

            # Filter successful pages
            successful_pages = [page for page in scraped_pages if page.success]

            logger.info(
                f"Scraping complete: {len(successful_pages)}/{len(selected)} pages extracted"
            )

            # Emit signal with scraped pages
            self.continue_clicked.emit(successful_pages)
        else:
            # Re-enable button if user cancels
            self.continue_button.setEnabled(len(self.selected_urls) > 0)
            logger.info("Scraping cancelled by user")

    def get_selected_urls(self) -> list[str]:
        """
        Return the list of selected URLs.

        Returns:
            List of selected URLs
        """
        return list(self.selected_urls.keys())
