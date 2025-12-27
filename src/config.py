"""
Application configuration management module.
Handles loading of default and user configurations.
"""

import os
from pathlib import Path
from typing import Any

import yaml
from dotenv import load_dotenv


class Config:
    """Application configuration manager."""

    def __init__(self) -> None:
        """Initialize the configuration manager."""
        # Load environment variables
        load_dotenv()

        # Configuration file paths
        self.project_root = Path(__file__).parent.parent
        self.config_dir = Path.home() / ".rag-browser"
        self.config_dir.mkdir(exist_ok=True)

        self.default_config_path = self.project_root / "config" / "default_config.yaml"
        self.user_config_path = self.config_dir / "user_config.yaml"

        # Load configuration
        self._config: dict[str, Any] = self._load_config()

    def _load_config(self) -> dict[str, Any]:
        """
        Load configuration by merging default and user configs.

        Returns:
            Dict containing the complete configuration
        """
        # Load default config
        with open(self.default_config_path, encoding="utf-8") as f:
            config = yaml.safe_load(f)

        # Merge with user config if it exists
        if self.user_config_path.exists():
            with open(self.user_config_path, encoding="utf-8") as f:
                user_config = yaml.safe_load(f)
                if user_config:
                    config = self._deep_merge(config, user_config)

        # Add API keys from environment variables
        self._load_api_keys(config)

        return config

    def _deep_merge(self, base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
        """
        Recursively merge two dictionaries.

        Args:
            base: Base dictionary
            override: Dictionary to merge

        Returns:
            Merged dictionary
        """
        result = base.copy()
        for key, value in override.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self._deep_merge(result[key], value)
            else:
                result[key] = value
        return result

    def _load_api_keys(self, config: dict[str, Any]) -> None:
        """
        Load API keys from environment variables.

        Args:
            config: Configuration to enrich
        """
        if "llm" in config:
            if "openai" in config["llm"]:
                api_key = os.getenv("OPENAI_API_KEY")
                if api_key:
                    config["llm"]["openai"]["api_key"] = api_key

            if "anthropic" in config["llm"]:
                api_key = os.getenv("ANTHROPIC_API_KEY")
                if api_key:
                    config["llm"]["anthropic"]["api_key"] = api_key

    def _filter_sensitive_data(self, config: dict[str, Any]) -> dict[str, Any]:
        """
        Filter sensitive data (API keys) from configuration.

        Args:
            config: Complete configuration

        Returns:
            Copy of configuration without sensitive data
        """
        import copy

        safe_config = copy.deepcopy(config)

        # List of sensitive keys to filter
        sensitive_keys = ["api_key", "password", "secret", "token"]

        def remove_sensitive(obj: Any) -> Any:
            """Recursively remove sensitive keys."""
            if isinstance(obj, dict):
                return {k: remove_sensitive(v) for k, v in obj.items() if k not in sensitive_keys}
            elif isinstance(obj, list):
                return [remove_sensitive(item) for item in obj]
            else:
                return obj

        return remove_sensitive(safe_config)

    def save_user_config(self) -> None:
        """
        Save user configuration.

        Note: Sensitive API keys are filtered to avoid exposing them in plain text.
        These keys should remain in environment variables.
        """
        # Create a copy of config without sensitive keys
        safe_config = self._filter_sensitive_data(self._config)

        with open(self.user_config_path, "w", encoding="utf-8") as f:
            yaml.dump(safe_config, f, default_flow_style=False, allow_unicode=True)

    def save(self) -> None:
        """Alias for save_user_config()."""
        self.save_user_config()

    def get(self, key_path: str, default: Any = None) -> Any:
        """
        Retrieve a configuration value via a dotted path.

        Args:
            key_path: Key path (e.g., "llm.ollama.base_url")
            default: Default value if key doesn't exist

        Returns:
            Configuration value or default

        Examples:
            >>> config.get("llm.provider")
            'ollama'
            >>> config.get("llm.ollama.base_url")
            'http://localhost:11434'
        """
        keys = key_path.split(".")
        value = self._config
        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return default
        return value

    def set(self, key_path: str, value: Any) -> None:
        """
        Set a configuration value via a dotted path.

        Args:
            key_path: Key path (e.g., "llm.provider")
            value: New value

        Examples:
            >>> config.set("llm.provider", "openai")
            >>> config.set("llm.temperature", 0.8)
        """
        keys = key_path.split(".")
        target = self._config
        for key in keys[:-1]:
            if key not in target:
                target[key] = {}
            target = target[key]
        target[keys[-1]] = value

    def get_llm_config(self, provider: str | None = None) -> dict[str, Any]:
        """
        Retrieve LLM configuration for a specific provider.

        Args:
            provider: Provider name (ollama, openai, anthropic).
                     If None, uses the default provider.

        Returns:
            LLM configuration
        """
        if provider is None:
            provider = self.get("llm.provider", "ollama")

        base_config = {
            "temperature": self.get("llm.temperature", 0.7),
            "max_tokens": self.get("llm.max_tokens", 2000),
        }

        provider_config = self.get(f"llm.{provider}", {})
        return {**base_config, **provider_config}

    @property
    def config(self) -> dict[str, Any]:
        """Return the complete configuration."""
        return self._config


# Global configuration instance
_config_instance: Config | None = None


def get_config() -> Config:
    """
    Return the global configuration instance (singleton).

    Returns:
        Config instance
    """
    global _config_instance
    if _config_instance is None:
        _config_instance = Config()
    return _config_instance


def reload_config() -> Config:
    """
    Reload the configuration.

    Returns:
        New Config instance
    """
    global _config_instance
    _config_instance = Config()
    return _config_instance
