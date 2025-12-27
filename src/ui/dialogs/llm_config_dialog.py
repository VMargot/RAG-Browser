"""
LLM configuration settings dialog.
"""

from loguru import logger
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QDoubleSpinBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
)

from src.config import get_config
from src.services.llm.factory import test_llm_connection


class LLMConfigDialog(QDialog):
    """Dialog for configuring LLM parameters."""

    def __init__(self, parent=None):
        """
        Initialize the configuration dialog.

        Args:
            parent: Parent widget
        """
        super().__init__(parent)
        self.config = get_config()
        self.setWindowTitle("LLM Configuration")
        self.setModal(True)
        self.setMinimumWidth(500)

        self._setup_ui()
        self._load_current_config()

        logger.info("LLMConfigDialog initialized")

    def _setup_ui(self):
        """Configure the user interface."""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)

        # Title
        title = QLabel("Language Models Configuration")
        title_font = QFont()
        title_font.setPointSize(14)
        title_font.setBold(True)
        title.setFont(title_font)
        layout.addWidget(title)

        # Provider selection
        provider_group = self._create_provider_group()
        layout.addWidget(provider_group)

        # Ollama config
        self.ollama_group = self._create_ollama_group()
        layout.addWidget(self.ollama_group)

        # OpenAI config
        self.openai_group = self._create_openai_group()
        layout.addWidget(self.openai_group)

        # Anthropic config
        self.anthropic_group = self._create_anthropic_group()
        layout.addWidget(self.anthropic_group)

        # General parameters
        general_group = self._create_general_group()
        layout.addWidget(general_group)

        # Buttons
        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()

        test_btn = QPushButton("Test Connection")
        test_btn.clicked.connect(self._test_connection)
        buttons_layout.addWidget(test_btn)

        save_btn = QPushButton("Save")
        save_btn.clicked.connect(self._save_config)
        buttons_layout.addWidget(save_btn)

        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        buttons_layout.addWidget(cancel_btn)

        layout.addLayout(buttons_layout)

        # Connect provider change
        self.provider_combo.currentTextChanged.connect(self._on_provider_changed)

    def _create_provider_group(self) -> QGroupBox:
        """Create the provider selection group."""
        group = QGroupBox("LLM Provider")
        layout = QFormLayout(group)

        self.provider_combo = QComboBox()
        self.provider_combo.addItems(["ollama", "openai", "anthropic"])
        layout.addRow("Provider:", self.provider_combo)

        return group

    def _create_ollama_group(self) -> QGroupBox:
        """Create the Ollama configuration group."""
        group = QGroupBox("Ollama Configuration (Local)")
        layout = QFormLayout(group)

        self.ollama_url = QLineEdit()
        self.ollama_url.setPlaceholderText("http://localhost:11434")
        layout.addRow("URL:", self.ollama_url)

        # ComboBox for models + refresh button
        model_layout = QHBoxLayout()
        self.ollama_model = QComboBox()
        self.ollama_model.setEditable(True)  # Allow manual typing
        self.ollama_model.setPlaceholderText("Select or enter a model")
        model_layout.addWidget(self.ollama_model, stretch=1)

        self.ollama_refresh_btn = QPushButton("Refresh")
        self.ollama_refresh_btn.setToolTip("Refresh models list")
        self.ollama_refresh_btn.setMaximumWidth(80)
        self.ollama_refresh_btn.clicked.connect(self._refresh_ollama_models)
        model_layout.addWidget(self.ollama_refresh_btn)

        layout.addRow("Model:", model_layout)

        self.ollama_timeout = QSpinBox()
        self.ollama_timeout.setRange(10, 300)
        self.ollama_timeout.setValue(60)
        self.ollama_timeout.setSuffix(" s")
        layout.addRow("Timeout:", self.ollama_timeout)

        return group

    def _create_openai_group(self) -> QGroupBox:
        """Create the OpenAI configuration group."""
        group = QGroupBox("OpenAI Configuration")
        layout = QFormLayout(group)

        self.openai_api_key = QLineEdit()
        self.openai_api_key.setPlaceholderText("sk-...")
        self.openai_api_key.setEchoMode(QLineEdit.EchoMode.Password)
        layout.addRow("API Key:", self.openai_api_key)

        self.openai_model = QComboBox()
        self.openai_model.addItems(["gpt-4o", "gpt-4o-mini", "gpt-4-turbo", "gpt-3.5-turbo"])
        layout.addRow("Model:", self.openai_model)

        self.openai_timeout = QSpinBox()
        self.openai_timeout.setRange(10, 300)
        self.openai_timeout.setValue(60)
        self.openai_timeout.setSuffix(" s")
        layout.addRow("Timeout:", self.openai_timeout)

        return group

    def _create_anthropic_group(self) -> QGroupBox:
        """Create the Anthropic configuration group."""
        group = QGroupBox("Anthropic Configuration (Claude)")
        layout = QFormLayout(group)

        self.anthropic_api_key = QLineEdit()
        self.anthropic_api_key.setPlaceholderText("sk-ant-...")
        self.anthropic_api_key.setEchoMode(QLineEdit.EchoMode.Password)
        layout.addRow("API Key:", self.anthropic_api_key)

        self.anthropic_model = QComboBox()
        self.anthropic_model.addItems(
            ["claude-3-5-sonnet-20241022", "claude-3-5-haiku-20241022", "claude-3-opus-20240229"]
        )
        layout.addRow("Model:", self.anthropic_model)

        self.anthropic_timeout = QSpinBox()
        self.anthropic_timeout.setRange(10, 300)
        self.anthropic_timeout.setValue(60)
        self.anthropic_timeout.setSuffix(" s")
        layout.addRow("Timeout:", self.anthropic_timeout)

        return group

    def _create_general_group(self) -> QGroupBox:
        """Create the general parameters group."""
        group = QGroupBox("Generation Parameters")
        layout = QFormLayout(group)

        self.temperature = QDoubleSpinBox()
        self.temperature.setRange(0.0, 2.0)
        self.temperature.setSingleStep(0.1)
        self.temperature.setValue(0.7)
        layout.addRow("Temperature:", self.temperature)

        self.max_tokens = QSpinBox()
        self.max_tokens.setRange(100, 8000)
        self.max_tokens.setSingleStep(100)
        self.max_tokens.setValue(2000)
        layout.addRow("Max tokens:", self.max_tokens)

        return group

    def _load_current_config(self):
        """Load the current configuration."""
        # Provider
        current_provider = self.config.get("llm.provider", "ollama")
        index = self.provider_combo.findText(current_provider)
        if index >= 0:
            self.provider_combo.setCurrentIndex(index)

        # Ollama
        self.ollama_url.setText(self.config.get("llm.ollama.base_url", "http://localhost:11434"))
        self.ollama_timeout.setValue(self.config.get("llm.ollama.timeout", 60))

        # Load Ollama models
        self._refresh_ollama_models()

        # Select configured model
        ollama_model = self.config.get("llm.ollama.model", "llama3.2")
        index = self.ollama_model.findText(ollama_model)
        if index >= 0:
            self.ollama_model.setCurrentIndex(index)
        else:
            # If model is not in list, add it
            self.ollama_model.addItem(ollama_model)
            self.ollama_model.setCurrentText(ollama_model)

        # OpenAI
        self.openai_api_key.setText(self.config.get("llm.openai.api_key", ""))
        openai_model = self.config.get("llm.openai.model", "gpt-4o-mini")
        index = self.openai_model.findText(openai_model)
        if index >= 0:
            self.openai_model.setCurrentIndex(index)
        self.openai_timeout.setValue(self.config.get("llm.openai.timeout", 60))

        # Anthropic
        self.anthropic_api_key.setText(self.config.get("llm.anthropic.api_key", ""))
        anthropic_model = self.config.get("llm.anthropic.model", "claude-3-5-sonnet-20241022")
        index = self.anthropic_model.findText(anthropic_model)
        if index >= 0:
            self.anthropic_model.setCurrentIndex(index)
        self.anthropic_timeout.setValue(self.config.get("llm.anthropic.timeout", 60))

        # General
        self.temperature.setValue(self.config.get("llm.temperature", 0.7))
        self.max_tokens.setValue(self.config.get("llm.max_tokens", 2000))

        # Show the appropriate group
        self._on_provider_changed(current_provider)

    def _on_provider_changed(self, provider: str):
        """Callback when provider changes."""
        # Hide all groups
        self.ollama_group.setVisible(False)
        self.openai_group.setVisible(False)
        self.anthropic_group.setVisible(False)

        # Show the appropriate group
        if provider == "ollama":
            self.ollama_group.setVisible(True)
        elif provider == "openai":
            self.openai_group.setVisible(True)
        elif provider == "anthropic":
            self.anthropic_group.setVisible(True)

    def _refresh_ollama_models(self):
        """Retrieve the list of models installed in Ollama."""
        import requests

        url = self.ollama_url.text() or "http://localhost:11434"

        # Disable button during loading
        self.ollama_refresh_btn.setEnabled(False)
        self.ollama_refresh_btn.setText("Loading...")

        try:
            # Ollama API call to list models
            response = requests.get(f"{url}/api/tags", timeout=5)
            response.raise_for_status()

            data = response.json()
            models = data.get("models", [])

            # Clear the combobox
            current_text = self.ollama_model.currentText()
            self.ollama_model.clear()

            if models:
                # Add found models
                model_names = [model.get("name", "") for model in models]
                model_names = [name for name in model_names if name]  # Filter empty ones

                if model_names:
                    self.ollama_model.addItems(sorted(model_names))
                    logger.info(f"✓ {len(model_names)} Ollama models found")

                    # Try to reselect previous model
                    index = self.ollama_model.findText(current_text)
                    if index >= 0:
                        self.ollama_model.setCurrentIndex(index)
                else:
                    self.ollama_model.addItem("llama3.2")
                    logger.warning("No models found, default model added")
            else:
                # No models, add a default one
                self.ollama_model.addItem("llama3.2")
                logger.warning("No models installed in Ollama")

                from PySide6.QtWidgets import QMessageBox

                QMessageBox.information(
                    self,
                    "No models found",
                    "No Ollama models were found.\n\n"
                    "To install a model:\n"
                    "1. Open a terminal\n"
                    "2. Run: ollama pull llama3.2\n\n"
                    "Then click the Refresh button again.",
                )

        except requests.Timeout:
            logger.error("Timeout while connecting to Ollama")
            self.ollama_model.addItem("llama3.2")

            from PySide6.QtWidgets import QMessageBox

            QMessageBox.warning(
                self,
                "Connection failed",
                f"Unable to connect to Ollama at {url}\n\n"
                "Check that Ollama is running:\n"
                "- Windows/Mac: Ollama must be running\n"
                "- Linux: sudo systemctl start ollama",
            )

        except Exception as e:
            logger.error(f"Error retrieving Ollama models: {e}")
            self.ollama_model.addItem("llama3.2")

            from PySide6.QtWidgets import QMessageBox

            QMessageBox.warning(
                self,
                "Error",
                f"Error while retrieving models:\n{e}\n\n" "A default model has been added.",
            )

        finally:
            # Re-enable button
            self.ollama_refresh_btn.setEnabled(True)
            self.ollama_refresh_btn.setText("Refresh")

    def _test_connection(self):
        """Test the connection to the LLM."""
        provider = self.provider_combo.currentText()
        logger.info(f"Testing connection to provider: {provider}")

        # Temporarily save the config
        self._apply_to_config()

        # Test
        try:
            success = test_llm_connection(provider)

            if success:
                QMessageBox.information(
                    self, "Test successful", f"Connection to provider '{provider}' successful!"
                )
            else:
                QMessageBox.warning(
                    self,
                    "Test failed",
                    f"Unable to connect to provider '{provider}'.\n\n"
                    "Check the configuration and that the service is accessible.",
                )

        except Exception as e:
            logger.error(f"Connection test error: {e}")
            QMessageBox.critical(self, "Error", f"Error during test:\n{e}")

    def _apply_to_config(self):
        """Apply dialog values to config."""
        # Provider
        self.config.set("llm.provider", self.provider_combo.currentText())

        # Ollama
        self.config.set("llm.ollama.base_url", self.ollama_url.text())
        self.config.set("llm.ollama.model", self.ollama_model.currentText())
        self.config.set("llm.ollama.timeout", self.ollama_timeout.value())

        # OpenAI
        self.config.set("llm.openai.api_key", self.openai_api_key.text())
        self.config.set("llm.openai.model", self.openai_model.currentText())
        self.config.set("llm.openai.timeout", self.openai_timeout.value())

        # Anthropic
        self.config.set("llm.anthropic.api_key", self.anthropic_api_key.text())
        self.config.set("llm.anthropic.model", self.anthropic_model.currentText())
        self.config.set("llm.anthropic.timeout", self.anthropic_timeout.value())

        # General
        self.config.set("llm.temperature", self.temperature.value())
        self.config.set("llm.max_tokens", self.max_tokens.value())

    def _save_config(self):
        """Save the configuration."""
        logger.info("Saving LLM configuration")

        # Validate
        provider = self.provider_combo.currentText()

        if provider == "openai" and not self.openai_api_key.text():
            QMessageBox.warning(
                self, "Incomplete configuration", "Please enter your OpenAI API key."
            )
            return

        if provider == "anthropic" and not self.anthropic_api_key.text():
            QMessageBox.warning(
                self, "Incomplete configuration", "Please enter your Anthropic API key."
            )
            return

        # Apply
        self._apply_to_config()

        # Save to disk
        try:
            self.config.save()
            QMessageBox.information(
                self,
                "Configuration saved",
                "Configuration has been saved successfully.\n\n"
                "It will be used during the next indexation.",
            )
            self.accept()

        except Exception as e:
            logger.error(f"Config save error: {e}")
            QMessageBox.critical(self, "Error", f"Error while saving:\n{e}")
