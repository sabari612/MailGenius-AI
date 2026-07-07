"""File handling utilities."""

import json
from datetime import datetime
from pathlib import Path
from typing import Any


def read_text_file(path: Path) -> str:
    """Read text content from a file."""
    return path.read_text(encoding="utf-8")


def read_json_file(path: Path) -> list[dict[str, Any]] | dict[str, Any]:
    """Read JSON data from a file."""
    if not path.exists():
        return []
    content = path.read_text(encoding="utf-8")
    if not content.strip():
        return []
    return json.loads(content)


def write_json_file(path: Path, data: Any) -> None:
    """Write JSON data to a file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, default=str), encoding="utf-8")


def list_text_files(directory: Path, extension: str = ".txt") -> list[Path]:
    """List text files in a directory."""
    if not directory.exists():
        return []
    return sorted(directory.glob(f"*{extension}"))


def timestamp_slug() -> str:
    """Generate a timestamp-based slug for filenames."""
    return datetime.now().strftime("%Y%m%d_%H%M%S")
