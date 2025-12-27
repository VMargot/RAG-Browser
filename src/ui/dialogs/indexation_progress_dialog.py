"""
Progress dialog for indexation with loading bar.
"""

from loguru import logger
from PySide6.QtCore import Qt, QThread, QTimer, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import QDialog, QLabel, QProgressBar, QVBoxLayout


class IndexationWorker(QThread):
    """Worker thread to execute indexation without blocking the UI."""

    # Signals
    progress = Signal(int, int, int, str)  # step, current, total, message
    finished = Signal(object)  # IndexationResult
    error = Signal(str)

    def __init__(self, indexer, pages):
        super().__init__()
        self.indexer = indexer
        self.pages = pages

    def run(self):
        """Execute indexation in a separate thread."""
        try:

            def on_progress(step, current, total, message):
                self.progress.emit(step, current, total, message)

            result = self.indexer.index_scraped_pages(self.pages, on_progress)
            self.finished.emit(result)

        except Exception as e:
            logger.exception(f"Error in IndexationWorker: {e}")
            self.error.emit(str(e))


class IndexationProgressDialog(QDialog):
    """Dialog with progress bar for indexation."""

    def __init__(self, total_pages: int, parent=None):
        super().__init__(parent)
        self.total_pages = total_pages
        self.current_step = 0
        self.total_steps = 3
        self._setup_ui()

    def _setup_ui(self):
        self.setWindowTitle("Indexation in progress...")
        self.setModal(True)
        self.setMinimumWidth(500)
        self.setMinimumHeight(200)

        self.setWindowFlags(
            Qt.WindowType.Dialog | Qt.WindowType.CustomizeWindowHint | Qt.WindowType.WindowTitleHint
        )

        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)

        title = QLabel("Document Indexation")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        self.status_label = QLabel("Preparing...")
        status_font = QFont()
        status_font.setPointSize(12)
        self.status_label.setFont(status_font)
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setStyleSheet("color: #666666;")
        layout.addWidget(self.status_label)

        self.progress_bar = QProgressBar()
        self.progress_bar.setMinimum(0)
        self.progress_bar.setMaximum(100)
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setStyleSheet(
            """
            QProgressBar {
                border: 2px solid #E0E0E0;
                border-radius: 8px;
                text-align: center;
                height: 30px;
                background-color: #F5F5F5;
            }
            QProgressBar::chunk {
                background-color: #10A37F;
                border-radius: 6px;
            }
        """
        )
        layout.addWidget(self.progress_bar)

        self.details_label = QLabel(f"0 / {self.total_pages} pages processed")
        details_font = QFont()
        details_font.setPointSize(10)
        self.details_label.setFont(details_font)
        self.details_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.details_label.setStyleSheet("color: #888888;")
        layout.addWidget(self.details_label)

        layout.addStretch()

    def set_step(self, step: int, step_name: str):
        self.current_step = step
        self.status_label.setText(f"Step {step + 1}/{self.total_steps}: {step_name}")
        base_progress = (step / self.total_steps) * 100
        self.progress_bar.setValue(int(base_progress))

    def set_progress(self, current: int, total: int, message: str = ""):
        if total > 0:
            step_progress = (current / total) * (100 / self.total_steps)
            base_progress = (self.current_step / self.total_steps) * 100
            total_progress = int(base_progress + step_progress)
            self.progress_bar.setValue(total_progress)

        if message:
            self.details_label.setText(message)
        else:
            self.details_label.setText(f"{current} / {total} pages processed")

    def set_complete(self):
        self.progress_bar.setValue(100)
        self.status_label.setText("Indexation completed!")
        self.status_label.setStyleSheet("color: #10A37F; font-weight: bold;")
        QTimer.singleShot(1000, self.accept)

    def set_error(self, error_msg: str):
        self.status_label.setText("Error during indexation")
        self.status_label.setStyleSheet("color: #D32F2F; font-weight: bold;")
        self.details_label.setText(error_msg)
        self.progress_bar.setStyleSheet(
            """
            QProgressBar {
                border: 2px solid #E0E0E0;
                border-radius: 8px;
                text-align: center;
                height: 30px;
                background-color: #F5F5F5;
            }
            QProgressBar::chunk {
                background-color: #D32F2F;
                border-radius: 6px;
            }
        """
        )
