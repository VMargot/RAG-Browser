"""
Module centralisé pour les styles CSS de l'application.
"""


class Styles:
    """Styles CSS centralisés pour l'application RAG Browser."""

    # Couleurs de base
    PRIMARY_COLOR = "#10A37F"
    PRIMARY_DARK = "#0D8B6B"
    SECONDARY_COLOR = "#1a73e8"
    SECONDARY_HOVER = "#1557b0"
    SECONDARY_PRESSED = "#0d47a1"
    SUCCESS_COLOR = "#34a853"
    SUCCESS_HOVER = "#2d8e47"
    SUCCESS_PRESSED = "#1e7e34"
    DANGER_COLOR = "#ea4335"
    WARNING_BG = "#FFF9E6"
    WARNING_BORDER = "#FFD700"
    WARNING_TEXT = "#7A6900"

    # Couleurs UI
    WHITE = "#FFFFFF"
    BLACK = "#000000"
    DARK_BG = "#2D2D2D"
    DARK_HOVER = "#1F1F1F"
    DARK_PRESSED = "#0D0D0D"
    LIGHT_BG = "#F7F7F8"
    BORDER_COLOR = "#D0D0D0"
    DISABLED_BG = "#CCCCCC"
    DISABLED_TEXT = "#666666"
    SEPARATOR_COLOR = "#E0E0E0"
    TEXT_PRIMARY = "#1F1F1F"
    LINK_COLOR = "#10A37F"

    # Styles pour la zone de scroll
    SCROLL_AREA = """
        QScrollArea {
            border: none;
            background-color: white;
        }
    """

    # Styles pour les inputs de texte (ChatView)
    CHAT_INPUT = """
        QTextEdit {
            border: 1px solid #D0D0D0;
            border-radius: 22px;
            padding: 10px 16px;
            font-size: 14px;
            background-color: #F7F7F8;
            color: #1F1F1F;
        }
        QTextEdit:focus {
            border: 1px solid #10A37F;
            background-color: white;
        }
    """

    # Styles pour le bouton d'envoi (ChatView)
    SEND_BUTTON = """
        QPushButton {
            background-color: #2D2D2D;
            color: white;
            border: none;
            border-radius: 18px;
            font-size: 16px;
            font-weight: bold;
        }
        QPushButton:hover {
            background-color: #1F1F1F;
        }
        QPushButton:pressed {
            background-color: #0D0D0D;
        }
        QPushButton:disabled {
            background-color: #D0D0D0;
        }
    """

    # Styles pour le séparateur
    SEPARATOR = """
        background-color: #E0E0E0;
    """

    # Styles pour les boutons de recherche (SearchView)
    SEARCH_BUTTON = """
        QPushButton {
            background-color: #1a73e8;
            color: white;
            border: none;
            border-radius: 5px;
            font-size: 12pt;
            font-weight: bold;
        }
        QPushButton:hover {
            background-color: #1557b0;
        }
        QPushButton:pressed {
            background-color: #0d47a1;
        }
        QPushButton:disabled {
            background-color: #cccccc;
        }
    """

    # Styles pour le bouton "Continuer" (SearchView)
    CONTINUE_BUTTON = """
        QPushButton {
            background-color: #34a853;
            color: white;
            border: none;
            border-radius: 5px;
            font-size: 11pt;
            font-weight: bold;
        }
        QPushButton:hover {
            background-color: #2d8e47;
        }
        QPushButton:pressed {
            background-color: #1e7e34;
        }
        QPushButton:disabled {
            background-color: #cccccc;
            color: #666666;
        }
    """

    # Styles pour le label de conseils (SearchView)
    TIPS_LABEL = """
        QLabel {
            background-color: #FFF9E6;
            border-left: 3px solid #FFD700;
            padding: 10px;
            border-radius: 4px;
            color: #7A6900;
        }
    """

    @staticmethod
    def get_chat_input_style() -> str:
        """Retourne le style pour l'input de chat."""
        return Styles.CHAT_INPUT

    @staticmethod
    def get_send_button_style() -> str:
        """Retourne le style pour le bouton d'envoi."""
        return Styles.SEND_BUTTON

    @staticmethod
    def get_scroll_area_style() -> str:
        """Retourne le style pour la zone de scroll."""
        return Styles.SCROLL_AREA

    @staticmethod
    def get_separator_style() -> str:
        """Retourne le style pour le séparateur."""
        return Styles.SEPARATOR

    @staticmethod
    def get_search_button_style() -> str:
        """Retourne le style pour le bouton de recherche."""
        return Styles.SEARCH_BUTTON

    @staticmethod
    def get_continue_button_style() -> str:
        """Retourne le style pour le bouton Continuer."""
        return Styles.CONTINUE_BUTTON

    @staticmethod
    def get_tips_label_style() -> str:
        """Retourne le style pour le label de conseils."""
        return Styles.TIPS_LABEL
