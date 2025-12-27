"""
Tests pour le module de configuration.
"""

from src.config import Config, get_config, reload_config


class TestConfig:
    """Tests pour la classe Config."""

    def test_config_loads_successfully(self):
        """Test que la configuration se charge sans erreur."""
        config = get_config()
        assert config is not None
        assert isinstance(config.config, dict)

    def test_get_app_config(self):
        """Test la récupération de la config de l'application."""
        config = get_config()

        assert config.get("app.name") == "RAG Browser"
        assert config.get("app.version") == "0.1.0"
        assert config.get("app.max_selected_pages") == 5

    def test_get_llm_config(self):
        """Test la récupération de la config LLM."""
        config = get_config()

        assert config.get("llm.provider") in ["ollama", "openai", "anthropic"]
        assert config.get("llm.temperature") is not None
        assert config.get("llm.max_tokens") is not None

    def test_get_with_nested_keys(self):
        """Test la récupération de valeurs avec clés imbriquées."""
        config = get_config()

        assert config.get("llm.ollama.base_url") is not None
        assert config.get("llm.ollama.model") is not None
        assert config.get("rag.chunk_size") is not None

    def test_get_with_default(self):
        """Test la valeur par défaut quand la clé n'existe pas."""
        config = get_config()

        assert config.get("nonexistent.key", "default_value") == "default_value"
        assert config.get("llm.nonexistent", 42) == 42

    def test_set_value(self):
        """Test la modification de valeurs de configuration."""
        config = reload_config()  # Start fresh

        original_provider = config.get("llm.provider")
        config.set("llm.provider", "test_provider")
        assert config.get("llm.provider") == "test_provider"

        # Reset
        config.set("llm.provider", original_provider)

    def test_get_llm_config_default_provider(self):
        """Test la récupération de la config LLM pour le provider par défaut."""
        config = get_config()

        llm_config = config.get_llm_config()

        assert "temperature" in llm_config
        assert "max_tokens" in llm_config

    def test_get_llm_config_specific_provider(self):
        """Test la récupération de la config LLM pour un provider spécifique."""
        config = get_config()

        ollama_config = config.get_llm_config("ollama")
        assert "base_url" in ollama_config
        assert "model" in ollama_config


class TestConfigSingleton:
    """Tests pour les fonctions singleton."""

    def test_get_config_returns_same_instance(self):
        """Test que get_config retourne toujours la même instance."""
        config1 = get_config()
        config2 = get_config()

        assert config1 is config2

    def test_reload_config_creates_new_instance(self):
        """Test que reload_config crée une nouvelle instance."""
        config1 = get_config()
        config2 = reload_config()

        assert config1 is not config2

        # Le prochain appel à get_config retourne la nouvelle instance
        config3 = get_config()
        assert config3 is config2


class TestConfigPersistence:
    """Tests pour la persistence de la configuration."""

    def test_save_and_load_user_config(self, tmp_path):
        """Test la sauvegarde et le rechargement de la config utilisateur."""
        # Créer une config avec un path temporaire
        config = Config()
        config.user_config_path = tmp_path / "test_user_config.yaml"

        # Modifier et sauvegarder
        config.set("llm.provider", "test_provider")
        config.save_user_config()

        # Vérifier que le fichier existe
        assert config.user_config_path.exists()

        # Charger une nouvelle config avec le même path
        new_config = Config()
        new_config.user_config_path = tmp_path / "test_user_config.yaml"
        new_config._config = new_config._load_config()

        # La valeur devrait être persistée
        assert new_config.get("llm.provider") == "test_provider"
