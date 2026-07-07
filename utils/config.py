"""Application configuration loaded from environment variables."""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv
import os

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent


def _resolve_path(env_key: str, default: str) -> Path:
    """Resolve path from environment, supporting absolute and relative paths."""
    value = os.getenv(env_key, default)
    path = Path(value)
    return path if path.is_absolute() else BASE_DIR / value


@dataclass(frozen=True)
class AppConfig:
    """Central configuration for MailGenius AI."""

    app_title: str = field(default_factory=lambda: os.getenv("APP_TITLE", "MailGenius AI"))
    llm_provider: str = field(default_factory=lambda: os.getenv("LLM_PROVIDER", "ollama"))
    ollama_base_url: str = field(
        default_factory=lambda: os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    )
    ollama_model: str = field(default_factory=lambda: os.getenv("OLLAMA_MODEL", "llama3.2"))
    huggingface_api_token: str = field(default_factory=lambda: os.getenv("HUGGINGFACE_API_TOKEN", ""))
    huggingface_model: str = field(
        default_factory=lambda: os.getenv(
            "HUGGINGFACE_MODEL", "meta-llama/Llama-3.2-3B-Instruct"
        )
    )
    huggingface_endpoint_url: str = field(
        default_factory=lambda: os.getenv("HUGGINGFACE_ENDPOINT_URL", "")
    )
    max_tokens: int = field(default_factory=lambda: int(os.getenv("MAX_TOKENS", "2048")))
    temperature: float = field(default_factory=lambda: float(os.getenv("TEMPERATURE", "0.7")))
    history_dir: Path = field(default_factory=lambda: _resolve_path("HISTORY_DIR", "history"))
    reports_dir: Path = field(default_factory=lambda: _resolve_path("REPORTS_DIR", "reports"))
    sample_emails_dir: Path = field(
        default_factory=lambda: _resolve_path("SAMPLE_EMAILS_DIR", "sample_emails")
    )
    assets_dir: Path = field(default_factory=lambda: BASE_DIR / "assets")
    screenshots_dir: Path = field(default_factory=lambda: BASE_DIR / "screenshots")
    data_dir: Path = field(default_factory=lambda: BASE_DIR / "data")
    api_base_url: str = field(default_factory=lambda: os.getenv("API_BASE_URL", "http://localhost:8000"))
    jwt_secret_key: str = field(default_factory=lambda: os.getenv("JWT_SECRET_KEY", ""))

    def ensure_directories(self) -> None:
        """Create required directories if they do not exist."""
        for directory in (
            self.history_dir,
            self.reports_dir,
            self.sample_emails_dir,
            self.assets_dir,
            self.screenshots_dir,
            self.data_dir,
        ):
            directory.mkdir(parents=True, exist_ok=True)


_config: Optional[AppConfig] = None


def get_config() -> AppConfig:
    """Return singleton application configuration."""
    global _config
    if _config is None:
        _config = AppConfig()
        _config.ensure_directories()
    return _config
