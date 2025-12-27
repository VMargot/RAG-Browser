"""
Dialog de progression pour le scraping de pages web.
"""

from loguru import logger
from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import QDialog, QLabel, QProgressBar, QPushButton, QVBoxLayout

from src.search.web_scraper import WebScraper


class ScrapingWorker(QThread):
    """Worker thread pour le scraping sans bloquer l'UI."""

    # Signaux
    progress = Signal(int, str)  # (current, url)
    finished = Signal(list)  # list[ScrapedPage]
    error = Signal(str)

    def __init__(self, urls: list[str], parent=None):
        """
        Initialise le worker.

        Args:
            urls: Liste des URLs à scraper
            parent: Parent QObject
        """
        super().__init__(parent)
        self.urls = urls
        self.scraper = WebScraper()
        self._is_cancelled = False

    def run(self):
        """Exécute le scraping dans le thread."""
        try:
            results = []

            for i, url in enumerate(self.urls):
                if self._is_cancelled:
                    logger.info("Scraping annulé par l'utilisateur")
                    self.finished.emit(results)
                    return

                # Signaler la progression
                self.progress.emit(i + 1, url)

                # Scraper l'URL
                result = self.scraper.scrape_url(url)
                results.append(result)

                # Délai entre requêtes
                if i < len(self.urls) - 1:
                    self.msleep(int(self.scraper.delay * 1000))

            self.finished.emit(results)

        except Exception as e:
            logger.exception(f"Erreur dans le worker de scraping: {e}")
            self.error.emit(str(e))

    def cancel(self):
        """Annule le scraping."""
        self._is_cancelled = True


class ProgressDialog(QDialog):
    """Dialog affichant la progression du scraping."""

    def __init__(self, urls: list[str], parent=None):
        """
        Initialise le dialog de progression.

        Args:
            urls: Liste des URLs à scraper
            parent: Widget parent
        """
        super().__init__(parent)
        self.urls = urls
        self.results = []
        self.worker = None

        self._setup_ui()
        self._start_scraping()

    def _setup_ui(self):
        """Configure l'interface utilisateur."""
        self.setWindowTitle("Chargement des pages...")
        self.setModal(True)
        self.setMinimumWidth(500)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowType.WindowContextHelpButtonHint)

        layout = QVBoxLayout(self)
        layout.setSpacing(15)

        # Titre
        title_label = QLabel("📥 Téléchargement et extraction du contenu")
        title_font = QFont()
        title_font.setPointSize(12)
        title_font.setBold(True)
        title_label.setFont(title_font)
        layout.addWidget(title_label)

        # Barre de progression
        self.progress_bar = QProgressBar()
        self.progress_bar.setMinimum(0)
        self.progress_bar.setMaximum(len(self.urls))
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(True)
        layout.addWidget(self.progress_bar)

        # Label de statut
        self.status_label = QLabel("Préparation...")
        status_font = QFont()
        status_font.setPointSize(10)
        self.status_label.setFont(status_font)
        self.status_label.setWordWrap(True)
        layout.addWidget(self.status_label)

        # Label URL actuelle
        self.url_label = QLabel("")
        url_font = QFont()
        url_font.setPointSize(9)
        self.url_label.setFont(url_font)
        self.url_label.setStyleSheet("color: #666;")
        self.url_label.setWordWrap(True)
        layout.addWidget(self.url_label)

        # Bouton Annuler
        self.cancel_button = QPushButton("Annuler")
        self.cancel_button.clicked.connect(self._on_cancel)
        layout.addWidget(self.cancel_button)

    def _start_scraping(self):
        """Démarre le scraping dans un thread séparé."""
        self.worker = ScrapingWorker(self.urls)
        self.worker.progress.connect(self._on_progress)
        self.worker.finished.connect(self._on_finished)
        self.worker.error.connect(self._on_error)
        self.worker.start()

        logger.info(f"Démarrage du scraping de {len(self.urls)} pages")

    def _on_progress(self, current: int, url: str):
        """
        Callback appelé pour chaque progression.

        Args:
            current: Numéro de la page en cours (1-indexed)
            url: URL en cours de scraping
        """
        self.progress_bar.setValue(current)
        self.status_label.setText(f"Page {current}/{len(self.urls)}...")
        self.url_label.setText(f"URL: {url}")

    def _on_finished(self, results: list):
        """
        Callback appelé quand le scraping est terminé.

        Args:
            results: Liste des ScrapedPage
        """
        self.results = results

        # Compter les succès et échecs
        success_count = sum(1 for r in results if r.success)
        failed_count = len(results) - success_count

        logger.info(f"Scraping terminé: {success_count} réussis, {failed_count} échecs")

        # Mettre à jour l'UI
        self.progress_bar.setValue(len(self.urls))
        self.status_label.setText(
            f"✓ Terminé: {success_count} page(s) chargée(s), {failed_count} échec(s)"
        )
        self.url_label.setText("")
        self.cancel_button.setText("Fermer")
        self.cancel_button.clicked.disconnect()
        self.cancel_button.clicked.connect(self.accept)

        # Si tout est fini sans annulation, fermer automatiquement après un délai
        if not self.worker._is_cancelled:
            from PySide6.QtCore import QTimer

            QTimer.singleShot(1500, self.accept)

    def _on_error(self, error_msg: str):
        """
        Callback appelé en cas d'erreur.

        Args:
            error_msg: Message d'erreur
        """
        logger.error(f"Erreur de scraping: {error_msg}")

        self.status_label.setText(f"✗ Erreur: {error_msg}")
        self.status_label.setStyleSheet("color: red;")
        self.cancel_button.setText("Fermer")

    def _on_cancel(self):
        """Callback pour annuler le scraping."""
        if self.worker and self.worker.isRunning():
            logger.info("Annulation du scraping...")
            self.status_label.setText("Annulation en cours...")
            self.cancel_button.setEnabled(False)
            self.worker.cancel()
            self.worker.wait()

        self.reject()

    def get_results(self) -> list:
        """
        Retourne les résultats du scraping.

        Returns:
            Liste de ScrapedPage
        """
        return self.results

    def close_event(self, event):
        """
        Gère la fermeture du dialog.

        Args:
            event: QCloseEvent
        """
        if self.worker and self.worker.isRunning():
            self.worker.cancel()
            self.worker.wait()
        event.accept()
