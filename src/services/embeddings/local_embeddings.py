"""
Générateur d'embeddings utilisant Sentence Transformers (local).
"""

import numpy as np
from loguru import logger
from sentence_transformers import SentenceTransformer

from src.config import get_config
from src.services.embeddings.base import EmbeddingsBase


class LocalEmbeddings(EmbeddingsBase):
    """Générateur d'embeddings local avec Sentence Transformers."""

    def __init__(self, model_name: str = None) -> None:
        """
        Initialise le générateur d'embeddings.

        Args:
            model_name: Nom du modèle à utiliser (None = depuis config)
        """
        self.config = get_config()
        self.model_name = model_name or self.config.get("embeddings.model", "all-MiniLM-L6-v2")
        self.batch_size = self.config.get("embeddings.batch_size", 32)

        logger.info(f"Chargement du modèle d'embeddings: {self.model_name}")
        self.model = SentenceTransformer(self.model_name)
        logger.info(f"Modèle chargé: dimension {self.get_embedding_dim()}")

    def encode(self, texts: list[str]) -> np.ndarray:
        """
        Génère des embeddings pour une liste de textes.

        Args:
            texts: Liste de textes à encoder

        Returns:
            Array numpy de shape (len(texts), embedding_dim)
        """
        if not texts:
            return np.array([])

        logger.debug(f"Génération embeddings pour {len(texts)} textes")

        embeddings = self.model.encode(
            texts,
            batch_size=self.batch_size,
            show_progress_bar=False,
            convert_to_numpy=True,
        )

        return embeddings

    def encode_single(self, text: str) -> np.ndarray:
        """
        Génère un embedding pour un seul texte.

        Args:
            text: Texte à encoder

        Returns:
            Array numpy de shape (embedding_dim,)
        """
        if not text:
            return np.zeros(self.get_embedding_dim())

        embedding = self.model.encode(text, convert_to_numpy=True)
        return embedding

    def get_embedding_dim(self) -> int:
        """
        Retourne la dimension des embeddings.

        Returns:
            Dimension des vecteurs d'embeddings
        """
        return self.model.get_sentence_embedding_dimension()
