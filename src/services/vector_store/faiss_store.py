"""
Implémentation du vector store avec FAISS.
"""

from typing import Any

import faiss
import numpy as np
from loguru import logger

from src.config import get_config
from src.services.vector_store.base import VectorStoreBase


class FAISSVectorStore(VectorStoreBase):
    """Vector store utilisant FAISS pour la recherche de similarité."""

    def __init__(self, embedding_dim: int) -> None:
        """
        Initialise le vector store FAISS.

        Args:
            embedding_dim: Dimension des embeddings
        """
        self.config = get_config()
        self.embedding_dim = embedding_dim

        # Créer l'index FAISS (IndexFlatL2 = recherche exacte)
        self.index = faiss.IndexFlatL2(embedding_dim)

        # Stocker les textes et métadonnées séparément
        self.texts: list[str] = []
        self.metadatas: list[dict[str, Any]] = []

        logger.info(f"FAISS vector store initialisé (dim={embedding_dim})")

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
        if len(texts) != len(embeddings) or len(texts) != len(metadatas):
            raise ValueError("texts, embeddings et metadatas doivent avoir la même longueur")

        if len(texts) == 0:
            return

        # Vérifier la dimension
        if embeddings.shape[1] != self.embedding_dim:
            raise ValueError(
                f"Dimension embeddings incorrecte: {embeddings.shape[1]} != {self.embedding_dim}"
            )

        # Convertir en float32 (requis par FAISS)
        embeddings = embeddings.astype(np.float32)

        # Ajouter à l'index FAISS
        self.index.add(embeddings)

        # Stocker textes et métadonnées
        self.texts.extend(texts)
        self.metadatas.extend(metadatas)

        logger.debug(f"Ajouté {len(texts)} documents au vector store (total: {self.get_count()})")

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
        if self.get_count() == 0:
            logger.warning("Vector store vide, aucun résultat")
            return []

        # Limiter k au nombre de documents
        k = min(k, self.get_count())

        # Préparer l'embedding (doit être 2D pour FAISS)
        if query_embedding.ndim == 1:
            query_embedding = query_embedding.reshape(1, -1)

        query_embedding = query_embedding.astype(np.float32)

        # Rechercher dans FAISS
        distances, indices = self.index.search(query_embedding, k)

        # Convertir distances L2 en scores de similarité (plus petit = meilleur)
        # Score = 1 / (1 + distance)
        scores = 1 / (1 + distances[0])

        # Construire les résultats
        results = []
        for idx, score in zip(indices[0], scores, strict=False):
            if idx < len(self.texts):  # Vérification de sécurité
                results.append((self.texts[idx], float(score), self.metadatas[idx]))

        logger.debug(f"Recherche retournée: {len(results)} résultats")
        return results

    def clear(self) -> None:
        """Vide complètement le store."""
        self.index.reset()
        self.texts.clear()
        self.metadatas.clear()
        logger.info("Vector store vidé")

    def get_count(self) -> int:
        """
        Retourne le nombre de documents dans le store.

        Returns:
            Nombre de documents
        """
        return self.index.ntotal
