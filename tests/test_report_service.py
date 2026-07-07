"""Tests for report generation service."""

from services.report_service import ReportService
from utils.config import AppConfig


class TestReportService:
    def test_generate_docx(self, temp_dirs):
        config = AppConfig()
        config.ensure_directories()
        service = ReportService(config)
        path = service.generate_docx(
            title="Test Report",
            content="Line one\nLine two",
            metadata={"tone": "Professional"},
        )
        assert path.exists()
        assert path.suffix == ".docx"

    def test_generate_pdf(self, temp_dirs):
        config = AppConfig()
        config.ensure_directories()
        service = ReportService(config)
        path = service.generate_pdf(
            title="Test Report",
            content="Line one\nLine two",
        )
        assert path.exists()
        assert path.suffix == ".pdf"

    def test_list_and_delete_reports(self, temp_dirs):
        config = AppConfig()
        config.ensure_directories()
        service = ReportService(config)
        path = service.generate_pdf("Report", "Content")
        reports = service.list_reports()
        assert len(reports) >= 1
        assert service.delete_report(path) is True
        assert not path.exists()
