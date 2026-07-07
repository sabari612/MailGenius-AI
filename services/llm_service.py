"""LLM service supporting Ollama and HuggingFace providers."""

from abc import ABC, abstractmethod
from typing import Optional

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_ollama import ChatOllama

from prompts.email_prompts import EmailPrompts
from utils.config import AppConfig, get_config


class BaseLLMProvider(ABC):
    """Abstract base class for LLM providers."""

    def __init__(self, config: AppConfig) -> None:
        self.config = config
        self._model: Optional[BaseChatModel] = None

    @abstractmethod
    def get_model(self) -> BaseChatModel:
        """Return configured chat model instance."""

    def generate(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """Generate text response from the LLM."""
        model = self.get_model()
        messages = []
        if system_prompt:
            messages.append(SystemMessage(content=system_prompt))
        messages.append(HumanMessage(content=prompt))
        response = model.invoke(messages)
        return response.content if hasattr(response, "content") else str(response)


class OllamaProvider(BaseLLMProvider):
    """Ollama LLM provider."""

    def get_model(self) -> BaseChatModel:
        if self._model is None:
            self._model = ChatOllama(
                base_url=self.config.ollama_base_url,
                model=self.config.ollama_model,
                temperature=self.config.temperature,
                num_predict=self.config.max_tokens,
            )
        return self._model


class HuggingFaceProvider(BaseLLMProvider):
    """HuggingFace LLM provider via LangChain integration."""

    def get_model(self) -> BaseChatModel:
        if self._model is None:
            try:
                from langchain_huggingface import ChatHuggingFace, HuggingFaceEndpoint
            except ImportError as exc:
                raise ImportError(
                    "langchain-huggingface is required for HuggingFace provider. "
                    "Install with: pip install langchain-huggingface"
                ) from exc

            endpoint_url = self.config.huggingface_endpoint_url
            if endpoint_url:
                llm = HuggingFaceEndpoint(
                    endpoint_url=endpoint_url,
                    huggingfacehub_api_token=self.config.huggingface_api_token or None,
                    max_new_tokens=self.config.max_tokens,
                    temperature=self.config.temperature,
                )
            else:
                llm = HuggingFaceEndpoint(
                    repo_id=self.config.huggingface_model,
                    huggingfacehub_api_token=self.config.huggingface_api_token or None,
                    max_new_tokens=self.config.max_tokens,
                    temperature=self.config.temperature,
                )
            self._model = ChatHuggingFace(llm=llm)
        return self._model


class LLMService:
    """Facade for LLM operations across providers."""

    PROVIDERS = {
        "ollama": OllamaProvider,
        "huggingface": HuggingFaceProvider,
    }

    def __init__(self, config: Optional[AppConfig] = None) -> None:
        self.config = config or get_config()
        self._provider: Optional[BaseLLMProvider] = None
        self._current_provider_name: Optional[str] = None

    @property
    def provider_name(self) -> str:
        """Return active provider name."""
        return self.config.llm_provider.lower()

    def _get_provider(self) -> BaseLLMProvider:
        """Get or create the active LLM provider."""
        provider_name = self.provider_name
        if self._provider is None or self._current_provider_name != provider_name:
            provider_class = self.PROVIDERS.get(provider_name)
            if provider_class is None:
                raise ValueError(f"Unsupported LLM provider: {provider_name}")
            self._provider = provider_class(self.config)
            self._current_provider_name = provider_name
        return self._provider

    def generate(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """Generate LLM response."""
        system = system_prompt or EmailPrompts.SYSTEM_PROMPT
        return self._get_provider().generate(prompt, system)

    def get_chat_model(self) -> BaseChatModel:
        """Return raw chat model for LangGraph and advanced use."""
        return self._get_provider().get_model()

    def update_config(self, config: AppConfig) -> None:
        """Update configuration and reset provider cache."""
        self.config = config
        self._provider = None
        self._current_provider_name = None

    def get_model_info(self) -> dict[str, str]:
        """Return current model configuration info."""
        if self.provider_name == "ollama":
            return {
                "provider": "Ollama",
                "model": self.config.ollama_model,
                "base_url": self.config.ollama_base_url,
            }
        return {
            "provider": "HuggingFace",
            "model": self.config.huggingface_model,
            "endpoint": self.config.huggingface_endpoint_url or "Default Inference API",
        }

    def test_connection(self) -> tuple[bool, str]:
        """Test LLM connection with a simple prompt."""
        try:
            response = self.generate("Reply with exactly: Connection successful.")
            if response:
                return True, "Connection successful."
            return False, "Empty response received from model."
        except Exception as exc:
            return False, f"Connection failed: {exc}"
