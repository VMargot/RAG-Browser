"""
Main window of the RAG Browser application.
"""

from loguru import logger
from PySide6.QtGui import QAction
from PySide6.QtWidgets import QMainWindow, QStackedWidget

from src.config import get_config
from src.ui.home_view import HomeView
from src.ui.search_view import SearchView


class MainWindow(QMainWindow):
    """Main application window."""

    def __init__(self):
        """Initialize the main window."""
        super().__init__()
        self.config = get_config()
        self.scraped_pages = []  # Scraped pages from search view
        self.indexer = None  # Will be initialized on first indexation
        self.rag_engine = None  # Will be initialized after indexation
        self.rag_pipeline = None  # RAG Pipeline (Phase E)

        self._setup_ui()
        self._create_menu_bar()

        logger.info("Main window initialized")

    def _setup_ui(self):
        """Configure the user interface."""
        # Window configuration
        self.setWindowTitle(f"{self.config.get('app.name')} v{self.config.get('app.version')}")
        self.setMinimumSize(900, 600)
        self.resize(1100, 700)

        # Central widget with stack for navigation
        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)

        # View 0: Home (Google style)
        self.home_view = HomeView()
        self.home_view.search_requested.connect(self._on_home_search)
        self.stack.addWidget(self.home_view)

        # View 1: Search
        self.search_view = SearchView()
        self.search_view.continue_clicked.connect(self._on_search_continue)
        self.stack.addWidget(self.search_view)

        # View 2: Chat
        from src.ui.chat_view import ChatView

        self.chat_view = ChatView()
        self.chat_view.new_search_requested.connect(self._on_new_search)
        self.stack.addWidget(self.chat_view)

        # Start with home view
        self.stack.setCurrentWidget(self.home_view)

    def _create_menu_bar(self):
        """Create the menu bar."""
        menubar = self.menuBar()

        # File Menu
        file_menu = menubar.addMenu("&File")

        # New Search Action
        new_search_action = QAction("&New Search", self)
        new_search_action.setShortcut("Ctrl+N")
        new_search_action.triggered.connect(self._on_new_search)
        file_menu.addAction(new_search_action)

        file_menu.addSeparator()

        # LLM Configuration Action
        config_llm_action = QAction("&LLM Configuration...", self)
        config_llm_action.setShortcut("Ctrl+,")
        config_llm_action.triggered.connect(self._show_llm_config)
        file_menu.addAction(config_llm_action)

        file_menu.addSeparator()

        # Quit Action
        quit_action = QAction("&Quit", self)
        quit_action.setShortcut("Ctrl+Q")
        quit_action.triggered.connect(self.close)
        file_menu.addAction(quit_action)

        # View Menu
        view_menu = menubar.addMenu("&View")

        # Home View Action
        home_view_action = QAction("&Home", self)
        home_view_action.setShortcut("Ctrl+H")
        home_view_action.triggered.connect(self._show_home_view)
        view_menu.addAction(home_view_action)

        # Search View Action
        search_view_action = QAction("&Search", self)
        search_view_action.setShortcut("Ctrl+1")
        search_view_action.triggered.connect(self._show_search_view)
        view_menu.addAction(search_view_action)

        # Chat View Action
        self.chat_view_action = QAction("&Chat", self)
        self.chat_view_action.setShortcut("Ctrl+2")
        self.chat_view_action.setEnabled(False)  # Will be enabled after indexation
        self.chat_view_action.triggered.connect(self._show_chat_view)
        view_menu.addAction(self.chat_view_action)

        # Help Menu
        help_menu = menubar.addMenu("&Help")

        # About Action
        about_action = QAction("&About", self)
        about_action.triggered.connect(self._show_about)
        help_menu.addAction(about_action)

        # Debug Menu (for testing RAG)
        debug_menu = menubar.addMenu("&Debug")

        # Test RAG Action
        test_rag_action = QAction("Test &RAG", self)
        test_rag_action.setShortcut("Ctrl+T")
        test_rag_action.triggered.connect(self._test_rag)
        debug_menu.addAction(test_rag_action)

    def _on_search_continue(self, scraped_pages: list):
        """
        Callback called when user continues from search view.

        Args:
            scraped_pages: List of ScrapedPage
        """
        self.scraped_pages = scraped_pages
        success_count = len(scraped_pages)

        logger.info(f"Starting indexation of {success_count} scraped pages")

        # Initialize indexer if necessary
        if self.indexer is None:
            from PySide6.QtWidgets import QMessageBox

            from src.indexer.indexer import Indexer

            try:
                logger.info("Loading embeddings model...")
                self.indexer = Indexer()
                logger.info("Indexer initialized successfully")

            except Exception as e:
                logger.exception(f"Error initializing indexer: {e}")
                QMessageBox.critical(self, "Error", f"Unable to initialize indexer:\n{e}")
                return

        # Index the pages
        try:
            from PySide6.QtWidgets import QMessageBox

            from src.ui.dialogs.indexation_progress_dialog import (
                IndexationProgressDialog,
                IndexationWorker,
            )

            # Progress dialog with progress bar
            progress_dialog = IndexationProgressDialog(scraped_pages, self)
            progress_dialog.show()

            # Create and configure worker
            self.indexation_worker = IndexationWorker(self.indexer, scraped_pages)

            # Connect signals
            self.indexation_worker.progress.connect(
                lambda step, current, total, message: self._on_indexation_progress(
                    progress_dialog, step, current, total, message
                )
            )
            self.indexation_worker.finished.connect(
                lambda result: self._on_indexation_finished(progress_dialog, result)
            )
            self.indexation_worker.error.connect(
                lambda error: self._on_indexation_error(progress_dialog, error)
            )

            # Start indexation in thread
            self.indexation_worker.start()

        except Exception as e:
            logger.exception(f"Error during indexation: {e}")
            from PySide6.QtWidgets import QMessageBox

            QMessageBox.critical(
                self, "Indexation Error", f"An error occurred during indexation:\n{e}"
            )

    def _on_indexation_progress(self, dialog, step, current, total, message):
        """Callback for indexation progress."""
        step_names = [
            "Cleaning and chunking",
            "Generating embeddings",
            "Vector indexation",
        ]

        if step < len(step_names):
            dialog.set_step(step, step_names[step])

        dialog.set_progress(current, total, message)

        # Force UI refresh
        from PySide6.QtWidgets import QApplication

        QApplication.processEvents()

    def _on_indexation_finished(self, dialog, result):
        """Callback when indexation is complete."""
        if result.success:
            dialog.set_complete()

            # Initialize RAG engine
            try:
                from PySide6.QtWidgets import QMessageBox

                from src.rag.engine import RAGEngine
                from src.services.llm.factory import create_llm_client

                logger.info("Initializing RAG Engine...")
                llm_client = create_llm_client()
                self.rag_engine = RAGEngine(self.indexer, llm_client)
                logger.info("RAG Engine initialized")

                # Pass RAG to ChatView
                self.chat_view.set_rag_engine(self.rag_engine)

                # Enable Chat menu
                self.chat_view_action.setEnabled(True)

                index_stats = self.indexer.get_index_stats()
                message = (
                    f"Indexation and RAG initialized!\n\n"
                    f"Indexed pages: {result.total_documents}\n"
                    f"Chunks created: {result.total_chunks}\n"
                    f"Embedding dimension: {result.embedding_dim}\n"
                    f"Embedding model: {index_stats['model_name']}\n"
                    f"LLM: {llm_client.get_model_name()}\n\n"
                    "You can now chat with the ChatBot!"
                )

                QMessageBox.information(self, "Indexation and RAG Ready", message)

                # Navigate to chat view
                self.stack.setCurrentWidget(self.chat_view)
                logger.info(f"Navigation to chat view - {result.total_chunks} chunks indexed")

            except Exception as e:
                logger.error(f"RAG initialization error: {e}")
                from PySide6.QtWidgets import QMessageBox

                message = (
                    f"Indexation complete!\n\n"
                    f"Indexed pages: {result.total_documents}\n"
                    f"Chunks created: {result.total_chunks}\n\n"
                    f"RAG Error: {e}\n\n"
                    "Indexation succeeded but RAG could not be initialized."
                )

                QMessageBox.warning(self, "Indexation Successful, RAG Failed", message)

        else:
            dialog.set_error(result.error or "Unknown error")
            from PySide6.QtWidgets import QMessageBox

            QMessageBox.warning(self, "Indexation Error", f"Indexation failed:\n{result.error}")

    def _on_indexation_error(self, dialog, error):
        """Callback in case of indexation error."""
        logger.error(f"Indexation error: {error}")
        dialog.set_error(error)

        from PySide6.QtWidgets import QMessageBox

        QMessageBox.critical(self, "Indexation Error", f"An error occurred:\n{error}")

    def _on_home_search(self, query: str):
        """
        Callback called when user launches a search from home page.

        Args:
            query: Search query
        """
        logger.info(f"Navigation to search with query: {query}")
        # Go to search view and launch search
        self.stack.setCurrentWidget(self.search_view)
        # Fill search field and launch
        self.search_view.search_input.setText(query)
        self.search_view._on_search()

    def _on_new_search(self):
        """Callback for new search."""
        # Return to home page instead of search view
        self._show_home_view()
        logger.info("New search")

    def _show_home_view(self):
        """Display home view."""
        self.stack.setCurrentWidget(self.home_view)
        self.home_view.clear_search()
        logger.debug("Displaying home view")

    def _show_search_view(self):
        """Display search view."""
        self.stack.setCurrentWidget(self.search_view)
        logger.debug("Displaying search view")

    def _show_chat_view(self):
        """Display chat view."""
        self.stack.setCurrentWidget(self.chat_view)
        logger.debug("Displaying chat view")

    def _show_llm_config(self):
        """Display LLM configuration dialog."""
        from src.ui.dialogs import LLMConfigDialog

        dialog = LLMConfigDialog(self)
        dialog.exec()

    def _show_about(self):
        """Display About dialog."""
        from PySide6.QtWidgets import QMessageBox

        about_text = f"""
        <h2>{self.config.get("app.name")}</h2>
        <p>Version {self.config.get("app.version")}</p>
        <p>Web browser with DuckDuckGo search and RAG ChatBot</p>

        <p><b>Current phase:</b> E - RAG Pipeline</p>

        <p><b>Technologies:</b></p>
        <ul>
            <li>PySide6 (Qt for Python)</li>
            <li>DuckDuckGo Search</li>
            <li>LangChain & LangGraph</li>
            <li>FAISS (vector store)</li>
            <li>Sentence Transformers</li>
        </ul>
        """

        QMessageBox.about(self, "About", about_text)

    def _test_rag(self):
        """Test RAG engine with a question."""
        if self.rag_engine is None:
            from PySide6.QtWidgets import QMessageBox

            QMessageBox.warning(
                self,
                "RAG Not Initialized",
                "You must first index documents.\n\n"
                "1. Perform a search\n"
                "2. Select pages\n"
                "3. Wait for indexation",
            )
            return

        from PySide6.QtCore import Qt
        from PySide6.QtWidgets import QInputDialog, QMessageBox, QProgressDialog

        # Ask for question
        question, ok = QInputDialog.getText(
            self, "Test RAG", "Ask your question about the indexed documents:"
        )

        if not ok or not question.strip():
            return

        # Show progress
        progress = QProgressDialog("Generating response...", None, 0, 0, self)
        progress.setWindowTitle("RAG")
        progress.setWindowModality(Qt.WindowModality.WindowModal)
        progress.show()

        try:
            # Query RAG
            result = self.rag_engine.query(question)
            progress.close()

            # Format response
            message = f"Question: {result.query}\n\n"
            message += f"Answer:\n{result.answer}\n\n"
            message += f"Sources ({len(result.sources)}):\n"

            for i, source in enumerate(result.sources[:3], 1):
                message += f"{i}. {source['title']} (score: {source['score']:.2f})\n"

            if len(result.sources) > 3:
                message += f"... and {len(result.sources) - 3} other(s)\n"

            message += "\nStatistics:\n"
            message += f"- Retrieved chunks: {result.retrieved_chunks}\n"
            message += f"- Relevant chunks: {result.relevant_chunks}"

            QMessageBox.information(self, "RAG Result", message)

        except Exception as e:
            progress.close()
            logger.exception(f"Error during RAG test: {e}")
            QMessageBox.critical(self, "RAG Error", f"Error during generation:\n{e}")
