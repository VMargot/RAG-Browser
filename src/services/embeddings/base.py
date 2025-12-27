"""
Abstract interface for embedding generators.
"""

from abc import ABC, abstractmethod

import numpy as np


class EmbeddingsBase(ABC):
    """Abstract interface for generating embeddings."""

    @abstractmethod
    def encode(self, texts: list[str]) -> np.ndarray:
        """
        Generates embeddings for a list of texts.

        Args:
            texts: List of texts to encode

        Returns:
            Numpy array of shape (len(texts), embedding_dim)
        """
        pass

    @abstractmethod
    def encode_single(self, text: str) -> np.ndarray:
        """
        Generates an embedding for a single text.

        Args:
            text: Text to encode

        Returns:
            Numpy array of shape (embedding_dim,)
        """
        pass

    @abstractmethod
    def get_embedding_dim(self) -> int:
        """
        Retourne la dimension des embeddings.

        Returns:
            Dimension des vecteurs d'embeddings
        """
        pass
