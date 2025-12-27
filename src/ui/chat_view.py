"""
Vue Chat pour interagir avec le RAG.
"""

from loguru import logger
from PySide6.QtCore import Qt, QThread, QTimer, Signal
from PySide6.QtGui import QKeyEvent
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QPushButton,
    QScrollArea,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from src.config import get_config
from src.rag.engine import RAGResult
from src.rag.state import RAGState
from src.ui.styles import Styles
from src.ui.widgets.chat_widgets import (
    MessageBubble,
    SourcesWidget,
    StreamingMessageBubble,
)

# Constantes UI
CHAT_TOP_MARGIN = 20  # Espacement haut de la zone de messages
CHAT_BOTTOM_MARGIN = 30  # Espacement bas pour éviter le scroll coupé
CHAT_MAX_WIDTH = 900  # Largeur max du container de messages (style ChatGPT)
INPUT_MAX_HEIGHT = 120  # Hauteur max du champ de texte
INPUT_MIN_HEIGHT = 44  # Hauteur min du champ de texte
SEND_BUTTON_SIZE = 36  # Taille du bouton d'envoi (carré)
SCROLL_DELAY_MS = 100  # Délai avant scroll auto (ms)
WORKER_TERMINATION_TIMEOUT_MS = 1000  # Timeout pour arrêter un worker (ms)
FALLBACK_CHUNK_SIZE = 50  # Taille des chunks pour simulation de streaming


class RAGWorker(QThread):
    """Worker thread pour exécuter le RAG sans bloquer l'UI."""

    finished = Signal(object)  # RAGResult
    error = Signal(str)
    chunk_received = Signal(str)  # Signal pour chaque chunk de streaming

    def __init__(self, rag_engine, question: str, stream: bool = False, parent=None):
        """
        Initialise le worker.

        Args:
            rag_engine: Instance du RAG engine
            question: Question à poser
            stream: Si True, active le streaming
            parent: Parent QObject
        """
        super().__init__(parent)
        self.rag_engine = rag_engine
        self.question = question
        self.stream = stream

    def run(self):
        """Exécute la requête RAG."""
        try:
            if self.stream:
                # Mode streaming
                self._run_streaming()
            else:
                # Mode normal
                result = self.rag_engine.query(self.question)
                self.finished.emit(result)
        except Exception as e:
            logger.exception(f"Erreur dans RAGWorker: {e}")
            self.error.emit(str(e))

    def _run_streaming(self):
        """Exécute le RAG en mode streaming."""
        logger.info(f"RAGWorker streaming: {self.question}")

        # 1. Créer l'état initial
        initial_state: RAGState = {
            "query": self.question,
            "retrieved_chunks": None,
            "reranked_chunks": None,
            "relevant_chunks": None,
            "answer": None,
            "sources": None,
            "error": None,
        }

        # 2. Exécuter retrieval, rerank, grade (sans generation)
        chain = self.rag_engine.chain

        # Retriever
        state = chain.retriever(initial_state)
        if state.get("error"):
            self.error.emit(state["error"])
            return

        # Reranker
        state = chain.reranker(state)

        # Grader
        state = chain.grader(state)

        # Extraire les chunks pertinents
        relevant_chunks = state.get("relevant_chunks", [])

        if not relevant_chunks:
            # Fallback
            self.chunk_received.emit(
                "Je n'ai pas trouvé d'information pertinente dans les documents indexés."
            )
            result = RAGResult(
                query=self.question,
                answer="Je n'ai pas trouvé d'information pertinente.",
                sources=[],
                retrieved_chunks=0,
                relevant_chunks=0,
            )
            self.finished.emit(result)
            return

        # 3. Construire le contexte
        context_parts = []
        for i, (text, _, metadata) in enumerate(relevant_chunks, 1):
            title = metadata.get("title", "Sans titre")
            url = metadata.get("url", "")
            context_parts.append(f"[{i}] {title} ({url})\n{text}")
        context = "\n\n".join(context_parts)

        # 4. Construire les messages
        system_prompt = chain.generator.system_prompt
        user_template = chain.generator.user_template
        user_content = user_template.format(query=self.question, context=context)

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content},
        ]

        # 5. Extraire les sources
        sources = []
        for _, score, metadata in relevant_chunks[:3]:  # Top 3
            sources.append(
                {
                    "title": metadata.get("title", "Sans titre"),
                    "url": metadata.get("url", ""),
                    "score": float(score),
                }
            )

        # 6. Streaming LLM
        full_answer = ""
        llm_client = self.rag_engine.llm_client

        logger.info(f"Démarrage streaming avec {llm_client.get_model_name()}")

        try:
            # Générer avec streaming
            stream = llm_client.generate(
                messages,
                temperature=chain.generator.temperature,
                max_tokens=chain.generator.max_tokens,
                stream=True,
            )

            chunk_count = 0
            for chunk in stream:
                full_answer += chunk
                chunk_count += 1
                self.chunk_received.emit(chunk)

            logger.info(f"Streaming terminé: {chunk_count} chunks, {len(full_answer)} chars")

        except Exception as e:
            logger.error(f"Erreur streaming: {e}")
            # Émettre un message d'erreur visible pour l'utilisateur
            error_notice = "\n\n⚠️ Le streaming a échoué, génération en mode standard...\n\n"
            self.chunk_received.emit(error_notice)

            # Fallback vers génération non-streaming
            logger.info("Fallback vers génération non-streaming")
            try:
                fallback_answer = llm_client.generate(messages, stream=False)
                full_answer = fallback_answer
                # Émettre le résultat par petits chunks pour simuler le streaming
                for i in range(0, len(fallback_answer), FALLBACK_CHUNK_SIZE):
                    self.chunk_received.emit(fallback_answer[i : i + FALLBACK_CHUNK_SIZE])
            except Exception as fallback_error:
                logger.error(f"Erreur fallback: {fallback_error}")
                full_answer = f"❌ Erreur lors de la génération: {fallback_error}"
                self.chunk_received.emit(full_answer)

        # 6. Résultat final
        result = RAGResult(
            query=self.question,
            answer=full_answer,
            sources=sources,
            retrieved_chunks=len(state.get("retrieved_chunks", [])),
            relevant_chunks=len(relevant_chunks),
        )
        self.finished.emit(result)


class ChatView(QWidget):
    """Vue principale pour le chat."""

    # Signaux
    new_search_requested = Signal()

    def __init__(self, rag_engine=None, parent=None):
        """
        Initialise la vue chat.

        Args:
            rag_engine: Instance du RAG engine (peut être None au départ)
            parent: Widget parent
        """
        super().__init__(parent)
        self.rag_engine = rag_engine
        self.conversation_history = []
        self.worker = None

        # Charger la limite d'historique depuis la config
        config = get_config()
        self.max_history = config.get("app.max_conversation_history", 100)

        self._setup_ui()

        logger.info("ChatView initialisée")

    def set_rag_engine(self, rag_engine):
        """
        Définit le RAG engine à utiliser.

        Args:
            rag_engine: Instance du RAG engine
        """
        self.rag_engine = rag_engine
        self.enable_input(True)
        logger.info("RAG engine défini dans ChatView")

    def _setup_ui(self):
        """Configure l'interface utilisateur."""
        layout = QVBoxLayout(self)
        layout.setSpacing(0)
        layout.setContentsMargins(0, 0, 0, 0)

        # Zone de messages EN HAUT (scroll area) - prend 4/5 de la hauteur
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setStyleSheet(Styles.get_scroll_area_style())

        # Container pour les messages avec max width pour centrer
        scroll_content = QWidget()
        scroll_content.setStyleSheet("background-color: white;")
        scroll_main_layout = QVBoxLayout(scroll_content)
        scroll_main_layout.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        scroll_main_layout.setContentsMargins(0, CHAT_TOP_MARGIN, 0, CHAT_BOTTOM_MARGIN)

        # Container centré avec max width (style ChatGPT)
        self.messages_container = QWidget()
        self.messages_container.setMaximumWidth(CHAT_MAX_WIDTH)
        self.messages_layout = QVBoxLayout(self.messages_container)
        self.messages_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.messages_layout.setSpacing(0)
        self.messages_layout.setContentsMargins(24, 0, 24, 0)

        scroll_main_layout.addWidget(self.messages_container)
        self.scroll_area.setWidget(scroll_content)
        layout.addWidget(self.scroll_area, 4)  # 4/5 de l'espace

        # Séparateur avant input
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setStyleSheet(Styles.get_separator_style())
        separator.setFixedHeight(1)
        layout.addWidget(separator)

        # Zone d'input EN BAS avec fond blanc - prend 1/5 de la hauteur
        input_container = QWidget()
        input_container.setStyleSheet("background-color: white;")
        input_container_layout = QVBoxLayout(input_container)
        input_container_layout.setContentsMargins(0, 0, 0, 0)

        input_area = self._create_input_area()
        input_container_layout.addWidget(input_area)

        layout.addWidget(input_container, 1)  # 1/5 de l'espace

    def _create_input_area(self) -> QWidget:
        """
        Crée la zone d'input.

        Returns:
            Widget zone d'input
        """
        input_widget = QWidget()
        input_widget.setStyleSheet("background-color: white;")
        input_main_layout = QHBoxLayout(input_widget)
        input_main_layout.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        input_main_layout.setContentsMargins(20, 16, 20, 16)

        # Container centré avec max width
        input_container = QWidget()
        input_container.setMaximumWidth(CHAT_MAX_WIDTH)
        input_layout = QHBoxLayout(input_container)
        input_layout.setContentsMargins(0, 0, 0, 0)
        input_layout.setSpacing(12)
        input_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # TextEdit pour la question avec style moderne (plus compact)
        self.input_text = QTextEdit()
        self.input_text.setPlaceholderText("Envoyez un message...")
        self.input_text.setMaximumHeight(INPUT_MAX_HEIGHT)
        self.input_text.setMinimumHeight(INPUT_MIN_HEIGHT)
        self.input_text.setStyleSheet(Styles.get_chat_input_style())
        self.input_text.installEventFilter(self)
        input_layout.addWidget(self.input_text, stretch=1)

        # Bouton Envoyer moderne (plus compact) - aligné verticalement avec le champ
        self.send_btn = QPushButton("↑")
        self.send_btn.setFixedSize(SEND_BUTTON_SIZE, SEND_BUTTON_SIZE)
        self.send_btn.setStyleSheet(Styles.get_send_button_style())
        self.send_btn.clicked.connect(self._send_message)
        input_layout.addWidget(self.send_btn, 0, Qt.AlignmentFlag.AlignVCenter)

        input_main_layout.addWidget(input_container)

        # Désactiver si pas de RAG
        if self.rag_engine is None:
            self.enable_input(False)

        return input_widget

    def eventFilter(self, obj, event):  # noqa: N802
        """
        Filtre les événements pour intercepter Entrée dans le champ de texte.

        Args:
            obj: Objet source de l'événement
            event: Événement à filtrer

        Returns:
            True si l'événement est géré, False sinon
        """
        if obj == self.input_text and event.type() == QKeyEvent.Type.KeyPress:
            # Si Entrée sans Shift -> envoyer le message
            if (
                event.key() == Qt.Key.Key_Return
                and not event.modifiers() & Qt.KeyboardModifier.ShiftModifier
            ):
                self._send_message()
                return True
            # Si Entrée avec Shift -> nouvelle ligne (comportement par défaut)
        return super().eventFilter(obj, event)

    def enable_input(self, enabled: bool):
        """
        Active/désactive la zone d'input.

        Args:
            enabled: True pour activer, False pour désactiver
        """
        self.input_text.setEnabled(enabled)
        self.send_btn.setEnabled(enabled)

    def _send_message(self):
        """Envoie un message au RAG."""
        question = self.input_text.toPlainText().strip()

        if not question:
            return

        if self.rag_engine is None:
            logger.warning("Tentative d'envoi sans RAG engine")
            return

        logger.info(f"Envoi question: {question}")

        # Cleanup du worker précédent s'il existe
        if self.worker is not None and self.worker.isRunning():
            logger.warning("Worker précédent encore actif, arrêt en cours...")
            self.worker.finished.disconnect()
            self.worker.error.disconnect()
            self.worker.chunk_received.disconnect()
            self.worker.terminate()
            self.worker.wait(WORKER_TERMINATION_TIMEOUT_MS)
            if self.worker.isRunning():
                logger.error("Impossible d'arrêter le worker précédent")
                return

        # Ajouter le message utilisateur
        self._add_message(question, is_user=True)

        # Vider l'input
        self.input_text.clear()

        # Désactiver l'input pendant le traitement
        self.enable_input(False)

        # Créer la bulle de message streaming (qui inclut déjà l'avatar)
        self.streaming_bubble = StreamingMessageBubble()
        self.messages_layout.addWidget(self.streaming_bubble)
        self._scroll_to_bottom()

        # Lancer le worker RAG avec streaming
        self.worker = RAGWorker(self.rag_engine, question, stream=True)
        self.worker.finished.connect(self._on_rag_finished)
        self.worker.error.connect(self._on_rag_error)
        self.worker.chunk_received.connect(self._on_chunk_received)
        self.worker.start()

    def _add_message(self, text: str, is_user: bool):
        """
        Ajoute un message à la conversation.

        Args:
            text: Contenu du message
            is_user: True si message utilisateur
        """
        bubble = MessageBubble(text, is_user)
        self.messages_layout.addWidget(bubble)
        self._scroll_to_bottom()

        # Sauvegarder dans l'historique avec limite
        self.conversation_history.append(
            {"role": "user" if is_user else "assistant", "content": text}
        )

        # Appliquer la limite : garder seulement les N derniers messages
        if len(self.conversation_history) > self.max_history:
            removed_count = len(self.conversation_history) - self.max_history
            self.conversation_history = self.conversation_history[-self.max_history :]
            logger.debug(f"Historique tronqué : {removed_count} messages supprimés")

    def _add_sources(self, sources: list):
        """
        Ajoute les sources après une réponse.

        Args:
            sources: Liste des sources
        """
        if sources:
            sources_widget = SourcesWidget(sources)
            self.messages_layout.addWidget(sources_widget)
            self._scroll_to_bottom()

    def _on_chunk_received(self, chunk: str):
        """
        Callback quand un chunk est reçu en streaming.

        Args:
            chunk: Chunk de texte
        """
        # Ajouter le chunk à la bulle de streaming
        if hasattr(self, "streaming_bubble"):
            self.streaming_bubble.append_chunk(chunk)
            self._scroll_to_bottom()

    def _on_rag_finished(self, result):
        """
        Callback quand le RAG a terminé.

        Args:
            result: RAGResult
        """
        logger.info("RAG terminé")

        # Finaliser la bulle de streaming
        if hasattr(self, "streaming_bubble"):
            self.streaming_bubble.finalize()

        # Sauvegarder dans l'historique
        self.conversation_history.append({"role": "assistant", "content": result.answer})

        # Ajouter les sources
        self._add_sources(result.sources)

        # Réactiver l'input
        self.enable_input(True)

        # Focus sur l'input
        self.input_text.setFocus()

    def _on_rag_error(self, error_msg: str):
        """
        Callback en cas d'erreur RAG.

        Args:
            error_msg: Message d'erreur
        """
        logger.error(f"Erreur RAG: {error_msg}")

        # Supprimer la bulle de streaming proprement
        if hasattr(self, "streaming_bubble") and self.streaming_bubble is not None:
            # Déconnecter tous les signaux potentiels avant suppression
            try:
                self.streaming_bubble.blockSignals(True)
            except Exception:
                pass
            self.streaming_bubble.deleteLater()
            self.streaming_bubble = None

        # Ajouter un message d'erreur
        error_text = f"❌ Erreur: {error_msg}"
        self._add_message(error_text, is_user=False)

        # Réactiver l'input
        self.enable_input(True)

    def _clear_conversation(self):
        """Efface toute la conversation."""
        logger.info("Effacement de la conversation")

        # Supprimer tous les widgets de messages
        while self.messages_layout.count():
            item = self.messages_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # Réinitialiser l'historique
        self.conversation_history.clear()

        # Focus sur l'input
        self.input_text.setFocus()

    def _scroll_to_bottom(self):
        """Scroll vers le bas de la zone de messages."""
        QTimer.singleShot(
            SCROLL_DELAY_MS,
            lambda: self.scroll_area.verticalScrollBar().setValue(
                self.scroll_area.verticalScrollBar().maximum()
            ),
        )
