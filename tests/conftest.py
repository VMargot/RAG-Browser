"""
Configuration pytest et fixtures communes.
"""

import tempfile
from collections.abc import Generator
from pathlib import Path

import pytest
import yaml


@pytest.fixture
def temp_config_dir() -> Generator[Path, None, None]:
    """
    Crée un répertoire temporaire pour les configs de test.

    Yields:
        Path vers le répertoire temporaire
    """
    with tempfile.TemporaryDirectory() as temp_dir:
        yield Path(temp_dir)


@pytest.fixture
def sample_config() -> dict:
    """
    Retourne une configuration de test simple.

    Returns:
        Dictionnaire de configuration
    """
    return {
        "app": {"name": "Test App", "version": "0.1.0", "max_selected_pages": 5},
        "llm": {
            "provider": "ollama",
            "temperature": 0.7,
            "ollama": {"base_url": "http://localhost:11434", "model": "llama3.2"},
        },
        "rag": {"chunk_size": 1000, "chunk_overlap": 200},
    }


@pytest.fixture
def create_config_file(temp_config_dir: Path):
    """
    Factory fixture pour créer des fichiers de config.

    Args:
        temp_config_dir: Répertoire temporaire

    Returns:
        Fonction pour créer des fichiers de config
    """

    def _create_file(filename: str, content: dict) -> Path:
        file_path = temp_config_dir / filename
        with open(file_path, "w", encoding="utf-8") as f:
            yaml.dump(content, f)
        return file_path

    return _create_file
