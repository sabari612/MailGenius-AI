"""Report generation service for DOCX and PDF exports."""

from datetime import datetime
from pathlib import Path
from typing import Optional

from docx import Document
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

from utils.config import AppConfig, get_config
from utils.file_utils import timestamp_slug
from utils.validators import sanitize_filename


class ReportService:
    """Generate email reports in DOCX and PDF formats."""

    def __init__(self, config: Optional[AppConfig] = None) -> None:
        self.config = config or get_config()

    def _build_filename(self, title: str, extension: str) -> Path:
        """Build a safe report filename."""
        safe_title = sanitize_filename(title)
        filename = f"{safe_title}_{timestamp_slug()}.{extension}"
        return self.config.reports_dir / filename

    def generate_docx(
        self,
        title: str,
        content: str,
        metadata: Optional[dict[str, str]] = None,
    ) -> Path:
        """Generate a DOCX report."""
        output_path = self._build_filename(title, "docx")
        doc = Document()

        doc.add_heading(title, level=0)
        doc.add_paragraph(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

        if metadata:
            doc.add_heading("Metadata", level=2)
            for key, value in metadata.items():
                doc.add_paragraph(f"{key.replace('_', ' ').title()}: {value}")

        doc.add_heading("Content", level=2)
        for paragraph in content.split("\n"):
            if paragraph.strip():
                doc.add_paragraph(paragraph)

        doc.save(str(output_path))
        return output_path

    def generate_pdf(
        self,
        title: str,
        content: str,
        metadata: Optional[dict[str, str]] = None,
    ) -> Path:
        """Generate a PDF report."""
        output_path = self._build_filename(title, "pdf")
        doc = SimpleDocTemplate(
            str(output_path),
            pagesize=letter,
            rightMargin=inch,
            leftMargin=inch,
            topMargin=inch,
            bottomMargin=inch,
        )

        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            "CustomTitle",
            parent=styles["Heading1"],
            fontSize=18,
            spaceAfter=12,
            textColor=colors.HexColor("#2563EB"),
        )
        body_style = ParagraphStyle(
            "CustomBody",
            parent=styles["Normal"],
            fontSize=11,
            leading=14,
            spaceAfter=6,
        )
        meta_style = ParagraphStyle(
            "MetaStyle",
            parent=styles["Normal"],
            fontSize=9,
            textColor=colors.HexColor("#64748B"),
        )

        story = []
        story.append(Paragraph(title, title_style))
        story.append(
            Paragraph(
                f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
                meta_style,
            )
        )
        story.append(Spacer(1, 0.2 * inch))

        if metadata:
            story.append(Paragraph("Metadata", styles["Heading2"]))
            for key, value in metadata.items():
                story.append(
                    Paragraph(
                        f"<b>{key.replace('_', ' ').title()}:</b> {value}",
                        body_style,
                    )
                )
            story.append(Spacer(1, 0.15 * inch))

        story.append(Paragraph("Content", styles["Heading2"]))
        for line in content.split("\n"):
            if line.strip():
                safe_line = line.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                story.append(Paragraph(safe_line, body_style))

        doc.build(story)
        return output_path

    def list_reports(self) -> list[Path]:
        """List all generated reports."""
        reports: list[Path] = []
        for ext in ("*.docx", "*.pdf"):
            reports.extend(self.config.reports_dir.glob(ext))
        return sorted(reports, key=lambda p: p.stat().st_mtime, reverse=True)

    def delete_report(self, path: Path) -> bool:
        """Delete a report file."""
        if path.exists() and path.parent == self.config.reports_dir:
            path.unlink()
            return True
        return False
