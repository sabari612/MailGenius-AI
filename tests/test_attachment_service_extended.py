"""Extended attachment service tests."""

from io import BytesIO

from docx import Document
from services.attachment_service import AttachmentService


class TestAttachmentServiceExtended:
    def test_extract_docx(self, mock_llm_service):
        doc = Document()
        doc.add_paragraph("Paragraph one")
        buffer = BytesIO()
        doc.save(buffer)
        service = AttachmentService(mock_llm_service)
        doc_type, text = service.extract_text("file.docx", buffer.getvalue())
        assert doc_type == "DOCX"
        assert "Paragraph one" in text

    def test_extract_pptx(self, mock_llm_service):
        from pptx import Presentation
        prs = Presentation()
        slide = prs.slides.add_slide(prs.slide_layouts[5])
        slide.shapes.title.text = "Slide Title"
        buffer = BytesIO()
        prs.save(buffer)
        service = AttachmentService(mock_llm_service)
        doc_type, text = service.extract_text("file.pptx", buffer.getvalue())
        assert doc_type == "PPTX"
        assert "Slide Title" in text
