"""
Google-inspired home view for RAG Browser.
"""

from loguru import logger
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


class HomeView(QWidget):
    """Minimalist Google-style home view."""

    # Signal emitted when user launches a search
    search_requested = Signal(str)  # query

    def __init__(self, parent=None):
        """
        Initialize the home view.

        Args:
            parent: Parent widget
        """
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self):
        """Configure the user interface."""
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(40, 0, 40, 40)
        main_layout.setSpacing(0)

        # Top spacer (for vertical centering)
        main_layout.addStretch(2)

        # "RAG Browser" logo Google style
        logo_label = QLabel("RAG Browser")
        logo_font = QFont()
        logo_font.setFamily("Arial")
        logo_font.setPointSize(72)
        logo_font.setBold(False)
        logo_label.setFont(logo_font)
        logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Google style colors (blue, red, yellow, green)
        logo_label.setStyleSheet(
            """
            QLabel {
                color: #4285f4;
                background-color: transparent;
            }
        """
        )
        main_layout.addWidget(logo_label)

        # Space between logo and search bar
        main_layout.addSpacing(30)

        # Container for search bar (centered with max-width)
        search_container = QWidget()
        search_container.setMaximumWidth(600)
        search_container_layout = QVBoxLayout(search_container)
        search_container_layout.setContentsMargins(0, 0, 0, 0)
        search_container_layout.setSpacing(20)

        # Search bar
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search the web")
        self.search_input.setMinimumHeight(46)
        self.search_input.returnPressed.connect(self._on_search)

        search_font = QFont()
        search_font.setPointSize(14)
        self.search_input.setFont(search_font)

        self.search_input.setStyleSheet(
            """
            QLineEdit {
                border: 1px solid #dfe1e5;
                border-radius: 24px;
                padding: 0 20px;
                background-color: white;
            }
            QLineEdit:hover {
                border: 1px solid #dfe1e5;
                box-shadow: 0 1px 6px rgba(32,33,36,.28);
            }
            QLineEdit:focus {
                border: 1px solid #dfe1e5;
                box-shadow: 0 1px 6px rgba(32,33,36,.28);
                outline: none;
            }
        """
        )
        search_container_layout.addWidget(self.search_input)

        # "Search" button
        self.search_button = QPushButton("Search")
        self.search_button.setMinimumHeight(36)
        self.search_button.setMinimumWidth(140)
        self.search_button.clicked.connect(self._on_search)
        self.search_button.setCursor(Qt.CursorShape.PointingHandCursor)

        button_font = QFont()
        button_font.setPointSize(10)
        self.search_button.setFont(button_font)

        self.search_button.setStyleSheet(
            """
            QPushButton {
                background-color: #f8f9fa;
                border: 1px solid #f8f9fa;
                border-radius: 4px;
                color: #3c4043;
                padding: 0 16px;
            }
            QPushButton:hover {
                box-shadow: 0 1px 1px rgba(0,0,0,.1);
                background-color: #f8f9fa;
                border: 1px solid #dadce0;
                color: #202124;
            }
            QPushButton:pressed {
                border: 1px solid #dadce0;
                background-color: #f1f3f4;
            }
        """
        )

        # Center the button
        button_layout = QHBoxLayout()
        button_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        button_layout.addWidget(self.search_button)
        search_container_layout.addLayout(button_layout)

        # Center the search container
        center_layout = QHBoxLayout()
        center_layout.addStretch()
        center_layout.addWidget(search_container)
        center_layout.addStretch()

        main_layout.addLayout(center_layout)

        # Bottom spacer
        main_layout.addStretch(3)

        # Footer with info
        footer_label = QLabel("RAG Browser - Intelligent AI-powered search")
        footer_font = QFont()
        footer_font.setPointSize(9)
        footer_label.setFont(footer_font)
        footer_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        footer_label.setStyleSheet(
            """
            QLabel {
                color: #70757a;
                padding: 20px;
            }
        """
        )
        main_layout.addWidget(footer_label)

        # Focus on search bar at startup
        self.search_input.setFocus()

    def _on_search(self):
        """Callback called when user launches a search."""
        query = self.search_input.text().strip()

        if not query:
            return

        logger.info(f"Search from home page: {query}")
        self.search_requested.emit(query)

    def clear_search(self):
        """Clear the search field."""
        self.search_input.clear()
        self.search_input.setFocus()
