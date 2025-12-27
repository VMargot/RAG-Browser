"""
Application logging management module using Loguru.
"""

import sys
from pathlib import Path

from loguru import logger

from src.config import get_config


def setup_logger(log_file: Path | None = None) -> None:
    """
    Configure Loguru for the application.

    Args:
        log_file: Optional path to a log file
    """
    config = get_config()

    # Remove the default handler
    logger.remove()

    # Log level from config
    log_level = config.get("logging.level", "INFO")

    # Custom format
    log_format = (
        "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
        "<level>{level: <8}</level> | "
        "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
        "<level>{message}</level>"
    )

    # Handler for console with colors
    logger.add(
        sys.stdout,
        format=log_format,
        level=log_level,
        colorize=True,
        backtrace=True,
        diagnose=True,
    )

    # Handler for file if specified
    file_path = log_file or config.get("logging.file")
    if file_path:
        file_path = Path(file_path)
        file_path.parent.mkdir(parents=True, exist_ok=True)

        logger.add(
            file_path,
            format=log_format,
            level=log_level,
            rotation="10 MB",  # Automatic rotation
            retention="1 week",  # Keep for 1 week
            compression="zip",  # Compress old logs
            backtrace=True,
            diagnose=True,
        )


def get_logger(name: str):
    """
    Returns the Loguru logger.

    Note: With Loguru, we always use the same global logger.
    The 'name' parameter is kept for compatibility but is not used.

    Args:
        name: Logger name (usually __name__)

    Returns:
        Configured Loguru logger
    """
    return logger


# Initialize the logger when module is loaded
try:
    setup_logger()
except Exception:
    # If config is not yet available, basic setup
    logger.remove()
    logger.add(sys.stdout, level="INFO")
