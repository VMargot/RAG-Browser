"""
Widget to display a search result with selection checkbox.
"""

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QCursor, QFont
from PySide6.QtWidgets import QCheckBox, QHBoxLayout, QLabel, QVBoxLayout, QWidget

from src.search.duckduckgo_client import SearchResult


class SearchResultItem(QWidget):
    """Widget representing a search result."""

    # Signal emitted when selection changes (url, selected)
    selection_changed = Signal(str, bool)

    def __init__(self, result: SearchResult, parent=None):
        """
        Initialize the result widget.

        Args:
            result: The search result to display
            parent: Parent widget
        """
        super().__init__(parent)
        self.result = result
        self._setup_ui()

    def _setup_ui(self):
        """Configure the user interface of the widget."""
        # Main horizontal layout
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(10)

        # Selection checkbox
        self.checkbox = QCheckBox()
        self.checkbox.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.checkbox.stateChanged.connect(self._on_selection_changed)
        main_layout.addWidget(self.checkbox, alignment=Qt.AlignmentFlag.AlignTop)

        # Vertical layout for content
        content_layout = QVBoxLayout()
        content_layout.setSpacing(5)

        # Title (clickable)
        self.title_label = QLabel(f"<b>{self._escape_html(self.result.title)}</b>")
        self.title_label.setWordWrap(True)
        self.title_label.setTextFormat(Qt.TextFormat.RichText)
        self.title_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextBrowserInteraction)
        self.title_label.setOpenExternalLinks(True)
        self.title_label.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))

        # Make the title clickable
        self.title_label.mousePressEvent = lambda _: self._open_url()

        font = QFont()
        font.setPointSize(11)
        self.title_label.setFont(font)
        content_layout.addWidget(self.title_label)

        # URL (in green, smaller)
        self.url_label = QLabel(
            f'<a href="{self.result.url}" style="color: #006621; text-decoration: none;">'
            f"{self._escape_html(self._shorten_url(self.result.url))}</a>"
        )
        self.url_label.setTextFormat(Qt.TextFormat.RichText)
        self.url_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextBrowserInteraction)
        self.url_label.setOpenExternalLinks(True)
        url_font = QFont()
        url_font.setPointSize(9)
        self.url_label.setFont(url_font)
        content_layout.addWidget(self.url_label)

        # Description
        self.desc_label = QLabel(self._escape_html(self.result.description))
        self.desc_label.setWordWrap(True)
        self.desc_label.setTextFormat(Qt.TextFormat.PlainText)
        desc_font = QFont()
        desc_font.setPointSize(10)
        self.desc_label.setFont(desc_font)
        content_layout.addWidget(self.desc_label)

        main_layout.addLayout(content_layout, stretch=1)

        # Widget style
        self.setStyleSheet(
            """
            SearchResultItem {
                background-color: white;
                border: 1px solid #ddd;
                border-radius: 5px;
            }
            SearchResultItem:hover {
                background-color: #f5f5f5;
            }
        """
        )

    def _escape_html(self, text: str) -> str:
        """
        Escape HTML characters in text.

        Args:
            text: Text to escape

        Returns:
            Text with escaped HTML characters
        """
        return (
            text.replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace('"', "&quot;")
            .replace("'", "&#39;")
        )

    def _shorten_url(self, url: str, max_length: int = 60) -> str:
        """
        Shorten a URL if it's too long.

        Args:
            url: URL to shorten
            max_length: Maximum length

        Returns:
            Shortened URL
        """
        if len(url) <= max_length:
            return url
        return url[:max_length] + "..."

    def _open_url(self):
        """Open the URL in the browser."""
        from PySide6.QtCore import QUrl
        from PySide6.QtGui import QDesktopServices

        QDesktopServices.openUrl(QUrl(self.result.url))

    def _on_selection_changed(self, state):
        """
        Callback called when the checkbox state changes.

        Args:
            state: New state of the checkbox
        """
        is_checked = state == Qt.CheckState.Checked.value
        self.selection_changed.emit(self.result.url, is_checked)

    def is_selected(self) -> bool:
        """
        Check if the result is selected.

        Returns:
            True if selected, False otherwise
        """
        return self.checkbox.isChecked()

    def set_selected(self, selected: bool):
        """
        Set the selection state.

        Args:
            selected: True to select, False to deselect
        """
        self.checkbox.setChecked(selected)

    def set_enabled(self, enabled: bool):
        """
        Enable or disable the widget.

        Args:
            enabled: True to enable, False to disable
        """
        self.checkbox.setEnabled(enabled)
        if not enabled:
            self.setStyleSheet(
                """
                SearchResultItem {
                    background-color: #f0f0f0;
                    border: 1px solid #ddd;
                    border-radius: 5px;
                    opacity: 0.6;
                }
            """
            )
