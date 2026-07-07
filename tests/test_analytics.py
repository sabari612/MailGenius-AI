"""Tests for analytics and database layer."""

from database import AnalyticsRepository, GmailCacheRepository
from services.analytics_service import AnalyticsService


class TestAnalyticsRepository:
    def test_record_and_metrics(self, temp_dirs):
        AnalyticsRepository.record("compose", tone="Professional", ai_score=90.0)
        metrics = AnalyticsRepository.get_dashboard_metrics()
        assert metrics["emails_today"] >= 1
        assert metrics["most_used_tone"] == "Professional"
        assert metrics["avg_ai_score"] > 0


class TestGmailCacheRepository:
    def test_upsert_and_search(self, temp_dirs):
        GmailCacheRepository.upsert(
            email_id="e1",
            thread_id="t1",
            subject="Invoice March",
            sender="billing@test.com",
            body="Invoice for March services",
            category="Invoices",
        )
        results = GmailCacheRepository.search_by_text("invoice")
        assert len(results) == 1
        assert results[0]["subject"] == "Invoice March"

    def test_get_unread(self, temp_dirs):
        GmailCacheRepository.upsert(
            email_id="e2", thread_id="t2", subject="Unread",
            sender="a@b.com", body="body", is_read=False,
        )
        unread = GmailCacheRepository.get_unread()
        assert len(unread) >= 1


class TestAnalyticsService:
    def test_track_context(self, temp_dirs):
        service = AnalyticsService()
        with service.track("compose", tone="Friendly") as ctx:
            ctx["ai_score"] = 88.0
        metrics = service.get_dashboard_metrics()
        assert metrics["emails_today"] >= 1
