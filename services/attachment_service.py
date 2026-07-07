"""Attachment text extraction and summarization service."""

from dataclasses import dataclass
from io import BytesIO
from pathlib import Path
from typing import Optional

from prompts.advanced_prompts import AdvancedPrompts
from services.llm_service import LLMService


@dataclass
class AttachmentSummary:
    """Result of attachment processing."""

    filename: str
    doc_type: str
    extracted_text: str
    summary: str
    word_count: int


class AttachmentService:
    """Extract and summarize PDF, DOCX, and PPTX attachments."""

    SUPPORTED = {".pdf", ".docx", ".pptx", ".txt"}

    def __init__(self, llm_service: Optional[LLMService] = None) -> None:
        self.llm = llm_service or LLMService()

    def extract_text(self, filename: str, file_bytes: bytes) -> tuple[str, str]:
        """Extract text from uploaded file. Returns (doc_type, text)."""
        ext = Path(filename).suffix.lower()

        if ext == ".pdf":
            return "PDF", self._extract_pdf(file_bytes)
        if ext == ".docx":
            return "DOCX", self._extract_docx(file_bytes)
        if ext == ".pptx":
            return "PPTX", self._extract_pptx(file_bytes)
        if ext == ".txt":
            return "TXT", file_bytes.decode("utf-8", errors="replace")
        raise ValueError(f"Unsupported file type: {ext}")

    def _extract_pdf(self, data: bytes) -> str:
        from pypdf import PdfReader
        reader = PdfReader(BytesIO(data))
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\n".join(pages)

    def _extract_docx(self, data: bytes) -> str:
        from docx import Document
        doc = Document(BytesIO(data))
        return "\n".join(p.text for p in doc.paragraphs if p.text.strip())

    def _extract_pptx(self, data: bytes) -> str:
        from pptx import Presentation
        prs = Presentation(BytesIO(data))
        texts: list[str] = []
        for slide in prs.slides:
            for shape in slide.shapes:
                if hasattr(shape, "text") and shape.text.strip():
                    texts.append(shape.text)
        return "\n".join(texts)

    def summarize(self, filename: str, file_bytes: bytes, max_chars: int = 8000) -> AttachmentSummary:
        """Extract text and generate AI summary."""
        doc_type, text = self.extract_text(filename, file_bytes)
        truncated = text[:max_chars]
        prompt = AdvancedPrompts.ATTACHMENT_SUMMARY.format(
            filename=filename,
            doc_type=doc_type,
            content=truncated,
        )
        summary = self.llm.generate(prompt)
        return AttachmentSummary(
            filename=filename,
            doc_type=doc_type,
            extracted_text=truncated,
            summary=summary,
            word_count=len(text.split()),
        )
