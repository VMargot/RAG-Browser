"""
Interface abstraite pour les vector stores.
"""

from abc import ABC, abstractmethod
from typing import Any

import numpy as np


class VectorStoreBase(ABC):
    """Interface abstraite pour les vector stores."""

    @abstractmethod
    def add_documents(
        self, texts: list[str], embeddings: np.ndarray, metadatas: list[dict[str, Any]]
    ) -> None:
        """
        Ajoute des documents avec leurs embeddings au store.

        Args:
            texts: Liste des textes
            embeddings: Array numpy des embeddings (shape: [n, dim])
            metadatas: Liste des métadonnées associées
        """
        pass

    @abstractmethod
    def search(
        self, query_embedding: np.ndarray, k: int = 5
    ) -> list[tuple[str, float, dict[str, Any]]]:
        """
        Recherche les k documents les plus similaires.

        Args:
            query_embedding: Embedding de la requête
            k: Nombre de résultats à retourner

        Returns:
            Liste de tuples (text, score, metadata)
        """
        pass

    @abstractmethod
    def clear(self) -> None:
        """Vide complètement le store."""
        pass

    @abstractmethod
    def get_count(self) -> int:
        """
        Retourne le nombre de documents dans le store.

        Returns:
            Nombre de documents
        """
        pass
