"""Ollama connectivity helpers."""

import httpx

from utils.config import get_config


def check_ollama_status() -> tuple[bool, str]:
    """Check whether Ollama is reachable and return a user-friendly message."""
    config = get_config()
    try:
        response = httpx.get(f"{config.ollama_base_url}/api/tags", timeout=3.0)
        if response.status_code == 200:
            models = response.json().get("models", [])
            model_names = [m.get("name", "") for m in models]
            if any(config.ollama_model in name for name in model_names):
                return True, f"Ollama is running. Model '{config.ollama_model}' is available."
            if model_names:
                return False, (
                    f"Ollama is running but model '{config.ollama_model}' is not installed. "
                    f"Run: ollama pull {config.ollama_model}"
                )
            return False, (
                f"Ollama is running but no models are installed. "
                f"Run: ollama pull {config.ollama_model}"
            )
        return False, f"Ollama returned status {response.status_code}."
    except httpx.ConnectError:
        return False, (
            "Ollama is not running. Install from https://ollama.com, then run: ollama serve"
        )
    except Exception as exc:
        return False, f"Could not reach Ollama: {exc}"
