"""
Widgets for chat messages.
"""

from PySide6.QtCore import Qt
from PySide6.QtGui import QCursor, QFont
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout


class MessageBubble(QFrame):
    """Widget representing a message in the chat."""

    def __init__(self, text: str, is_user: bool, parent=None):
        """
        Initialize a message bubble.

        Args:
            text: Message content
            is_user: True if user message, False if assistant
            parent: Parent widget
        """
        super().__init__(parent)
        self.text = text
        self.is_user = is_user

        self._setup_ui()

    def _setup_ui(self):
        """Configure the message interface in Claude/ChatGPT style."""
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 12, 0, 12)
        main_layout.setSpacing(16)

        # Avatar (circle with initial)
        avatar = QLabel("U" if self.is_user else "AI")
        avatar.setFixedSize(36, 36)
        avatar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        avatar_font = QFont()
        avatar_font.setPointSize(11)
        avatar_font.setBold(True)
        avatar.setFont(avatar_font)

        if self.is_user:
            avatar.setStyleSheet(
                """
                QLabel {
                    background-color: #8B5CF6;
                    color: white;
                    border-radius: 18px;
                }
            """
            )
        else:
            avatar.setStyleSheet(
                """
                QLabel {
                    background-color: #10A37F;
                    color: white;
                    border-radius: 18px;
                }
            """
            )

        main_layout.addWidget(avatar, 0, Qt.AlignmentFlag.AlignTop)

        # Container for content
        content_container = QVBoxLayout()
        content_container.setContentsMargins(0, 0, 0, 0)
        content_container.setSpacing(4)

        # Role label (You / Assistant)
        role_label = QLabel("You" if self.is_user else "Assistant")
        role_font = QFont()
        role_font.setPointSize(11)
        role_font.setBold(True)
        role_label.setFont(role_font)
        role_label.setStyleSheet("color: #1F1F1F;")
        content_container.addWidget(role_label)

        # Label for the message
        message_label = QLabel(self.text)
        message_label.setWordWrap(True)
        message_label.setTextFormat(Qt.TextFormat.MarkdownText)
        message_label.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
            | Qt.TextInteractionFlag.LinksAccessibleByMouse
        )
        message_font = QFont()
        message_font.setPointSize(14)
        message_label.setFont(message_font)
        message_label.setOpenExternalLinks(True)
        message_label.setStyleSheet(
            """
            QLabel {
                color: #2D2D2D;
                background-color: transparent;
                line-height: 1.6;
            }
        """
        )
        content_container.addWidget(message_label)

        main_layout.addLayout(content_container, 1)

        # No frame for the bubble itself
        self.setStyleSheet("background-color: transparent; border: none;")


class SourcesWidget(QFrame):
    """Widget to display sources (collapsible)."""

    def __init__(self, sources: list, parent=None):
        """
        Initialize the sources widget.

        Args:
            sources: List of sources (dicts with title, url, score)
            parent: Parent widget
        """
        super().__init__(parent)
        self.sources = sources
        self.is_expanded = False

        self._setup_ui()

    def _setup_ui(self):
        """Configure the sources interface in Claude/ChatGPT style."""
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 4, 0, 8)
        main_layout.setSpacing(16)

        # Spacer to align with messages (avatar + spacing)
        main_layout.addSpacing(52)  # 36px avatar + 16px spacing

        # Main container
        self.container = QFrame()
        container_layout = QVBoxLayout(self.container)
        container_layout.setContentsMargins(12, 10, 12, 10)
        container_layout.setSpacing(8)

        # Clickable header with expand/collapse button
        header_layout = QHBoxLayout()
        header_layout.setSpacing(8)

        # Expand/collapse button
        self.toggle_btn = QPushButton("▶")
        self.toggle_btn.setFixedSize(20, 20)
        self.toggle_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.toggle_btn.setStyleSheet(
            """
            QPushButton {
                background-color: transparent;
                border: none;
                color: #6B6B6B;
                font-size: 10px;
                padding: 0;
            }
            QPushButton:hover {
                color: #1F1F1F;
            }
        """
        )
        self.toggle_btn.clicked.connect(self._toggle_expanded)
        header_layout.addWidget(self.toggle_btn)

        # Title
        title_label = QLabel(f"📚 Sources ({len(self.sources)})")
        title_font = QFont()
        title_font.setBold(True)
        title_font.setPointSize(11)
        title_label.setFont(title_font)
        title_label.setStyleSheet("color: #6B6B6B;")
        header_layout.addWidget(title_label)
        header_layout.addStretch()

        container_layout.addLayout(header_layout)

        # Container for sources (initially hidden)
        self.sources_list = QFrame()
        self.sources_list.setVisible(False)
        sources_list_layout = QVBoxLayout(self.sources_list)
        sources_list_layout.setContentsMargins(0, 8, 0, 0)
        sources_list_layout.setSpacing(10)

        # Sources list
        for i, source in enumerate(self.sources, 1):
            title = source.get("title", "Untitled")
            url = source.get("url", "")
            score = source.get("score", 0)

            # Container for each source
            source_item = QVBoxLayout()
            source_item.setSpacing(2)

            # Source title
            title_text = f"**{i}. {title}**"
            title_label = QLabel(title_text)
            title_label.setWordWrap(True)
            title_label.setTextFormat(Qt.TextFormat.MarkdownText)
            title_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            title_font = QFont()
            title_font.setPointSize(12)
            title_label.setFont(title_font)
            title_label.setStyleSheet("color: #1F1F1F;")
            source_item.addWidget(title_label)

            # URL and score
            url_text = (
                f'<a href="{url}" style="color: #10A37F; '
                f'text-decoration: none;">{url}</a> · Score: {score:.2f}'
            )
            url_label = QLabel(url_text)
            url_label.setWordWrap(True)
            url_label.setTextFormat(Qt.TextFormat.RichText)
            url_label.setTextInteractionFlags(
                Qt.TextInteractionFlag.TextSelectableByMouse
                | Qt.TextInteractionFlag.LinksAccessibleByMouse
            )
            url_font = QFont()
            url_font.setPointSize(11)
            url_label.setFont(url_font)
            url_label.setStyleSheet("color: #6B6B6B;")
            url_label.setOpenExternalLinks(True)
            source_item.addWidget(url_label)

            sources_list_layout.addLayout(source_item)

        container_layout.addWidget(self.sources_list)

        # Modern style for the container
        self.container.setStyleSheet(
            """
            QFrame {
                background-color: #F9F9F9;
                border-radius: 8px;
                border: 1px solid #E5E5E5;
            }
        """
        )

        main_layout.addWidget(self.container, 1)

        # No style for the main widget
        self.setStyleSheet("background-color: transparent; border: none;")

    def _toggle_expanded(self):
        """Toggle the expanded/collapsed state."""
        self.is_expanded = not self.is_expanded
        self.sources_list.setVisible(self.is_expanded)
        self.toggle_btn.setText("▼" if self.is_expanded else "▶")


class StreamingMessageBubble(QFrame):
    """Widget to display a streaming message."""

    def __init__(self, parent=None):
        """Initialize the streaming message bubble."""
        super().__init__(parent)
        self.full_text = ""
        self._setup_ui()

    def _setup_ui(self):
        """Configure the interface in Claude/ChatGPT style."""
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 12, 0, 12)
        main_layout.setSpacing(16)

        # Assistant avatar
        avatar = QLabel("AI")
        avatar.setFixedSize(36, 36)
        avatar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        avatar_font = QFont()
        avatar_font.setPointSize(11)
        avatar_font.setBold(True)
        avatar.setFont(avatar_font)
        avatar.setStyleSheet(
            """
            QLabel {
                background-color: #10A37F;
                color: white;
                border-radius: 18px;
            }
        """
        )
        main_layout.addWidget(avatar, 0, Qt.AlignmentFlag.AlignTop)

        # Container for content
        content_container = QVBoxLayout()
        content_container.setContentsMargins(0, 0, 0, 0)
        content_container.setSpacing(4)

        # Role label
        role_label = QLabel("Assistant")
        role_font = QFont()
        role_font.setPointSize(11)
        role_font.setBold(True)
        role_label.setFont(role_font)
        role_label.setStyleSheet("color: #1F1F1F;")
        content_container.addWidget(role_label)

        # Label for the message
        self.message_label = QLabel()
        self.message_label.setWordWrap(True)
        self.message_label.setTextFormat(Qt.TextFormat.MarkdownText)
        self.message_label.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
            | Qt.TextInteractionFlag.LinksAccessibleByMouse
        )
        message_font = QFont()
        message_font.setPointSize(14)
        self.message_label.setFont(message_font)
        self.message_label.setOpenExternalLinks(True)
        self.message_label.setStyleSheet(
            """
            QLabel {
                color: #2D2D2D;
                background-color: transparent;
                line-height: 1.6;
            }
        """
        )
        content_container.addWidget(self.message_label)

        main_layout.addLayout(content_container, 1)

        # No frame for the bubble itself
        self.setStyleSheet("background-color: transparent; border: none;")

    def append_chunk(self, chunk: str):
        """Append a text chunk."""
        self.full_text += chunk
        self.message_label.setText(self.full_text + "▌")  # Blinking cursor

    def finalize(self):
        """Finalize the message (remove the cursor)."""
        self.message_label.setText(self.full_text)
