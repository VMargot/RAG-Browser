"""
Main entry point for the RAG Browser application.
"""

import sys

from loguru import logger
from PySide6.QtWidgets import QApplication

from src.config import get_config
from src.ui.main_window import MainWindow


def main() -> int:
    """
    Main application entry point.

    Returns:
        Application exit code
    """
    try:
        # Load configuration
        config = get_config()
        logger.info(f"Starting {config.get('app.name')} v{config.get('app.version')}")

        # Create Qt application
        app = QApplication(sys.argv)
        app.setApplicationName(config.get("app.name"))
        app.setApplicationVersion(config.get("app.version"))

        # Apply light style (Fusion)
        app.setStyle("Fusion")

        # Light palette
        from PySide6.QtGui import QColor, QPalette

        palette = QPalette()
        palette.setColor(QPalette.ColorRole.Window, QColor(255, 255, 255))
        palette.setColor(QPalette.ColorRole.WindowText, QColor(0, 0, 0))
        palette.setColor(QPalette.ColorRole.Base, QColor(255, 255, 255))
        palette.setColor(QPalette.ColorRole.AlternateBase, QColor(245, 245, 245))
        palette.setColor(QPalette.ColorRole.ToolTipBase, QColor(255, 255, 255))
        palette.setColor(QPalette.ColorRole.ToolTipText, QColor(0, 0, 0))
        palette.setColor(QPalette.ColorRole.Text, QColor(0, 0, 0))
        palette.setColor(QPalette.ColorRole.Button, QColor(240, 240, 240))
        palette.setColor(QPalette.ColorRole.ButtonText, QColor(0, 0, 0))
        palette.setColor(QPalette.ColorRole.Link, QColor(16, 163, 127))
        palette.setColor(QPalette.ColorRole.Highlight, QColor(16, 163, 127))
        palette.setColor(QPalette.ColorRole.HighlightedText, QColor(255, 255, 255))
        app.setPalette(palette)

        # Create and show main window
        main_window = MainWindow()
        main_window.show()

        logger.info("Application started successfully")

        # Start event loop
        return app.exec()

    except Exception as e:
        logger.exception(f"Fatal error during startup: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
