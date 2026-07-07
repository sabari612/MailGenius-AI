"""Tests for attachment service."""

from unittest.mock import patch

from services.attachment_service import AttachmentService


class TestAttachmentService:
    def test_extract_txt(self, mock_llm_service):
        service = AttachmentService(mock_llm_service)
        doc_type, text = service.extract_text("notes.txt", b"Hello attachment")
        assert doc_type == "TXT"
        assert text == "Hello attachment"

    def test_unsupported_type(self, mock_llm_service):
        service = AttachmentService(mock_llm_service)
        try:
            service.extract_text("file.xyz", b"data")
            assert False, "Should raise ValueError"
        except ValueError as exc:
            assert "Unsupported" in str(exc)

    def test_summarize(self, mock_llm_service):
        service = AttachmentService(mock_llm_service)
        result = service.summarize("notes.txt", b"Important project update content here.")
        assert result.doc_type == "TXT"
        assert result.summary == mock_llm_service.generate.return_value
        assert result.word_count >= 4

    def test_extract_pdf(self, mock_llm_service):
        service = AttachmentService(mock_llm_service)
        with patch.object(service, "_extract_pdf", return_value="PDF content"):
            doc_type, text = service.extract_text("doc.pdf", b"fake-pdf")
            assert doc_type == "PDF"
            assert text == "PDF content"
