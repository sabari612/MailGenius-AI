"""Shared pytest fixtures."""

import json
from pathlib import Path
from typing import Generator
from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def mock_llm_response() -> str:
    return (
        "Subject: Project Update\n\n"
        "Dear Team,\n\nThank you for your hard work.\n\nBest regards,\nAlex"
    )


@pytest.fixture
def mock_llm_json_scores() -> str:
    return json.dumps({
        "scores": {
            "professionalism": {"score": 92, "explanation": "Professional tone maintained."},
            "clarity": {"score": 88, "explanation": "Clear structure."},
            "grammar": {"score": 96, "explanation": "No grammar issues."},
            "confidence": {"score": 90, "explanation": "Assertive language."},
            "politeness": {"score": 85, "explanation": "Courteous closing."},
        },
        "overall_summary": "Strong email overall.",
        "top_improvements": ["Add specific deadline", "Shorten opening"],
    })


@pytest.fixture
def mock_llm_service(mock_llm_response):
    """Provide a mock LLM service."""
    mock = MagicMock()
    mock.generate.return_value = mock_llm_response
    mock.get_model_info.return_value = {
        "provider": "Mock",
        "model": "test-model",
    }
    return mock


@pytest.fixture
def temp_dirs(tmp_path, monkeypatch) -> Path:
    """Redirect data/history/reports to temp directories."""
    history_dir = tmp_path / "history"
    reports_dir = tmp_path / "reports"
    data_dir = tmp_path / "data"
    for d in (history_dir, reports_dir, data_dir):
        d.mkdir()

    monkeypatch.setenv("HISTORY_DIR", str(history_dir))
    monkeypatch.setenv("REPORTS_DIR", str(reports_dir))

    import database as db_module
    db_module.DB_PATH = data_dir / "test.db"
    db_module._schema_initialized = False

    import utils.config as config_module
    config_module._config = None

    return tmp_path


@pytest.fixture
def api_client(temp_dirs) -> Generator[TestClient, None, None]:
    """FastAPI test client."""
    from backend.main import app
    with TestClient(app) as client:
        yield client


@pytest.fixture
def auth_headers(api_client) -> dict[str, str]:
    """Return authorization headers with valid JWT."""
    response = api_client.post(
        "/auth/login",
        json={"email": "demo@mailgenius.ai", "password": "demo"},
    )
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
