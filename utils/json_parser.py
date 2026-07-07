"""JSON parsing utilities for structured LLM responses."""

import json
import re
from typing import Any, Optional


def extract_json(text: str) -> Optional[dict[str, Any]]:
    """Extract JSON object from LLM response text."""
    text = text.strip()

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    code_block = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.DOTALL)
    if code_block:
        try:
            return json.loads(code_block.group(1))
        except json.JSONDecodeError:
            pass

    brace_match = re.search(r"\{.*\}", text, re.DOTALL)
    if brace_match:
        try:
            return json.loads(brace_match.group(0))
        except json.JSONDecodeError:
            pass

    return None


def safe_get_score(data: dict[str, Any], key: str, default: int = 0) -> int:
    """Safely extract a numeric score from nested dict."""
    value = data.get(key, default)
    if isinstance(value, dict):
        return int(value.get("score", default))
    try:
        return int(value)
    except (TypeError, ValueError):
        return default
