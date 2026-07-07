"""History persistence service."""

import uuid
from dataclasses import asdict, dataclass, field
from datetime import datetime
from typing import Any, Optional

from utils.config import AppConfig, get_config
from utils.file_utils import read_json_file, write_json_file


@dataclass
class HistoryEntry:
    """Single history record for an email operation."""

    id: str
    operation: str
    input_summary: str
    output_content: str
    timestamp: str
    metadata: dict[str, str] = field(default_factory=dict)

    @classmethod
    def create(
        cls,
        operation: str,
        input_summary: str,
        output_content: str,
        metadata: Optional[dict[str, str]] = None,
    ) -> "HistoryEntry":
        """Create a new history entry with generated ID and timestamp."""
        return cls(
            id=str(uuid.uuid4())[:8],
            operation=operation,
            input_summary=input_summary[:200],
            output_content=output_content,
            timestamp=datetime.now().isoformat(),
            metadata=metadata or {},
        )


class HistoryService:
    """Manage email operation history."""

    HISTORY_FILE = "email_history.json"

    def __init__(self, config: Optional[AppConfig] = None) -> None:
        self.config = config or get_config()
        self.history_path = self.config.history_dir / self.HISTORY_FILE

    def _load_entries(self) -> list[dict[str, Any]]:
        """Load history entries from disk."""
        data = read_json_file(self.history_path)
        return data if isinstance(data, list) else []

    def _save_entries(self, entries: list[dict[str, Any]]) -> None:
        """Save history entries to disk."""
        write_json_file(self.history_path, entries)

    def add_entry(self, entry: HistoryEntry) -> HistoryEntry:
        """Add a new history entry."""
        entries = self._load_entries()
        entries.insert(0, asdict(entry))
        self._save_entries(entries[:500])
        return entry

    def get_all(self, limit: int = 50) -> list[HistoryEntry]:
        """Retrieve history entries."""
        entries = self._load_entries()[:limit]
        return [HistoryEntry(**entry) for entry in entries]

    def get_by_operation(self, operation: str, limit: int = 20) -> list[HistoryEntry]:
        """Filter history by operation type."""
        all_entries = self.get_all(limit=500)
        filtered = [e for e in all_entries if e.operation == operation]
        return filtered[:limit]

    def delete_entry(self, entry_id: str) -> bool:
        """Delete a history entry by ID."""
        entries = self._load_entries()
        updated = [e for e in entries if e.get("id") != entry_id]
        if len(updated) == len(entries):
            return False
        self._save_entries(updated)
        return True

    def clear_all(self) -> None:
        """Clear all history entries."""
        self._save_entries([])

    def get_statistics(self) -> dict[str, int]:
        """Return operation statistics for dashboard."""
        entries = self._load_entries()
        stats: dict[str, int] = {"total": len(entries)}
        for entry in entries:
            op = entry.get("operation", "unknown")
            stats[op] = stats.get(op, 0) + 1
        return stats

    def export_entries(self) -> list[dict[str, Any]]:
        """Export all entries as dictionaries."""
        return self._load_entries()
