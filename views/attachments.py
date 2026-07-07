"""Attachment summarization page."""

import streamlit as st

from components.ui_helpers import empty_state, page_header
from services.analytics_service import AnalyticsService
from services.attachment_service import AttachmentService
from services.history_service import HistoryEntry, HistoryService


def render_attachments_page(
    attachment_service: AttachmentService,
    history_service: HistoryService,
    analytics_service: AnalyticsService,
) -> None:
    """Render attachment upload and summarization page."""
    page_header(
        "Attachment Summarizer",
        "Upload PDF, DOCX, or PPTX files and get AI summaries for reply context.",
    )

    uploaded = st.file_uploader(
        "Upload attachment",
        type=["pdf", "docx", "pptx", "txt"],
        help="Supported: PDF, DOCX, PPTX, TXT",
    )

    if not uploaded:
        empty_state("No Attachment", "Upload a PDF, DOCX, PPTX, or TXT file to generate an AI summary.")
        return

    st.info(f"File: {uploaded.name} ({uploaded.size / 1024:.1f} KB)")

    if st.button("Summarize Attachment", type="primary", use_container_width=True):
        with st.spinner("Extracting and summarizing..."):
            with analytics_service.track("attachment_summary") as ctx:
                result = attachment_service.summarize(
                    uploaded.name, uploaded.read(),
                )
                ctx["ai_score"] = 90.0
            history_service.add_entry(HistoryEntry.create(
                "attachment_summary", uploaded.name, result.summary[:200],
            ))

        col1, col2 = st.columns(2)
        with col1:
            st.metric("Document Type", result.doc_type)
        with col2:
            st.metric("Word Count", result.word_count)

        st.subheader("AI Summary")
        st.markdown(
            f'<div class="email-preview">{result.summary}</div>',
            unsafe_allow_html=True,
        )

        with st.expander("Extracted Text Preview"):
            st.text(result.extracted_text[:2000])

        st.subheader("Suggested Reply Context")
        st.caption("Use this summary when composing your reply in Email Studio or AI Assistant.")
