"""Tests for history service."""

from services.history_service import HistoryEntry, HistoryService
from utils.config import AppConfig


class TestHistoryService:
    def test_add_and_retrieve(self, temp_dirs):
        config = AppConfig()
        config.ensure_directories()
        service = HistoryService(config)
        entry = HistoryEntry.create(
            operation="compose",
            input_summary="Test email",
            output_content="Generated content",
            metadata={"tone": "Professional"},
        )
        service.add_entry(entry)
        entries = service.get_all(limit=10)
        assert len(entries) == 1
        assert entries[0].operation == "compose"

    def test_filter_by_operation(self, temp_dirs):
        config = AppConfig()
        service = HistoryService(config)
        service.add_entry(HistoryEntry.create("compose", "a", "out1"))
        service.add_entry(HistoryEntry.create("reply", "b", "out2"))
        replies = service.get_by_operation("reply")
        assert len(replies) == 1
        assert replies[0].operation == "reply"

    def test_delete_entry(self, temp_dirs):
        config = AppConfig()
        service = HistoryService(config)
        entry = HistoryEntry.create("compose", "a", "out")
        service.add_entry(entry)
        assert service.delete_entry(entry.id) is True
        assert service.get_all() == []

    def test_statistics(self, temp_dirs):
        config = AppConfig()
        service = HistoryService(config)
        service.add_entry(HistoryEntry.create("compose", "a", "out"))
        stats = service.get_statistics()
        assert stats["total"] == 1
        assert stats["compose"] == 1

    def test_clear_all(self, temp_dirs):
        config = AppConfig()
        service = HistoryService(config)
        service.add_entry(HistoryEntry.create("compose", "a", "out"))
        service.clear_all()
        assert service.get_all() == []
