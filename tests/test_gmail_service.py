"""Tests for Gmail service."""

from services.gmail_service import GmailService


class TestGmailService:
    def test_demo_mode_loads_emails(self, temp_dirs):
        service = GmailService()
        service.enable_demo_mode()
        assert service.is_demo_mode is True
        assert service.is_connected is True
        messages = service.fetch_inbox()
        assert len(messages) >= 5

    def test_search_invoices(self, temp_dirs):
        service = GmailService()
        service.enable_demo_mode()
        invoices = service.search_invoices_last_month()
        assert len(invoices) >= 1
        assert any("invoice" in m.subject.lower() for m in invoices)

    def test_text_search(self, temp_dirs):
        service = GmailService()
        service.enable_demo_mode()
        results = service.search("meeting")
        assert len(results) >= 1

    def test_not_connected_initially(self, temp_dirs):
        service = GmailService()
        assert service.is_connected is False
