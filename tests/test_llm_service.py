"""Tests for LLM service."""

from unittest.mock import MagicMock

import pytest

from services.llm_service import LLMService
from utils.config import AppConfig


class TestLLMService:
    def test_get_model_info_ollama(self):
        config = AppConfig()
        service = LLMService(config)
        info = service.get_model_info()
        assert info["provider"] == "Ollama"
        assert "model" in info

    def test_generate_delegates_to_provider(self):
        config = AppConfig()
        service = LLMService(config)
        mock_provider = MagicMock()
        mock_provider.generate.return_value = "Generated text"
        service._provider = mock_provider
        service._current_provider_name = "ollama"
        result = service.generate("Test prompt")
        assert result == "Generated text"

    def test_unsupported_provider_raises(self, monkeypatch):
        monkeypatch.setenv("LLM_PROVIDER", "invalid")
        import utils.config as config_module
        config_module._config = None
        service = LLMService(AppConfig())
        with pytest.raises(ValueError, match="Unsupported"):
            service.generate("test")

    def test_test_connection_success(self):
        config = AppConfig()
        service = LLMService(config)
        mock_provider = MagicMock()
        mock_provider.generate.return_value = "Connection successful."
        service._provider = mock_provider
        service._current_provider_name = "ollama"
        ok, msg = service.test_connection()
        assert ok is True
        assert "successful" in msg.lower()

    def test_update_config_resets_provider(self):
        config = AppConfig()
        service = LLMService(config)
        service._provider = MagicMock()
        service.update_config(config)
        assert service._provider is None
