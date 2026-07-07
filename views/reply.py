"""Smart reply page."""

import streamlit as st

from components.email_preview import render_email_output
from services.email_service import EmailService
from services.history_service import HistoryEntry, HistoryService
from services.report_service import ReportService
from utils.constants import EMAIL_TONES
from utils.config import get_config
from utils.file_utils import list_text_files, read_text_file


def render_reply_page(
    email_service: EmailService,
    history_service: HistoryService,
    report_service: ReportService,
) -> None:
    """Render the smart reply page."""
    st.title("Smart Reply")
    st.markdown("Generate contextual replies to incoming emails.")

    config = get_config()
    sample_files = list_text_files(config.sample_emails_dir)

    with st.expander("Load Sample Email", expanded=False):
        if sample_files:
            sample_names = [f.stem.replace("_", " ").title() for f in sample_files]
            selected = st.selectbox("Choose sample", sample_names, key="reply_sample")
            if st.button("Load Sample"):
                idx = sample_names.index(selected)
                st.session_state.reply_email = read_text_file(sample_files[idx])
        else:
            st.caption("No sample emails available.")

    original_email = st.text_area(
        "Original Email",
        value=st.session_state.get("reply_email", ""),
        placeholder="Paste the email you want to reply to...",
        height=200,
        key="original_email_input",
    )

    col1, col2 = st.columns(2)
    with col1:
        reply_intent = st.text_input(
            "Reply Intent",
            placeholder="Accept the meeting and suggest an alternative time",
        )
    with col2:
        tone = st.selectbox("Tone", EMAIL_TONES, key="reply_tone")

    sender_name = st.text_input("Your Name (optional)", placeholder="John Smith")

    if st.button("Generate Reply", type="primary", use_container_width=True):
        if not original_email.strip() or not reply_intent.strip():
            st.error("Original email and reply intent are required.")
            return

        with st.spinner("Crafting your reply..."):
            try:
                result = email_service.reply(
                    original_email=original_email,
                    reply_intent=reply_intent,
                    tone=tone,
                    sender_name=sender_name,
                )
                st.session_state.reply_result = result.content
                history_service.add_entry(
                    HistoryEntry.create(
                        operation="reply",
                        input_summary=reply_intent[:200],
                        output_content=result.content,
                        metadata=result.metadata,
                    )
                )
            except Exception as exc:
                st.error(f"Reply generation failed: {exc}")
                return

    if "reply_result" in st.session_state:
        st.markdown("---")
        st.subheader("Generated Reply")
        render_email_output(st.session_state.reply_result)

        col_a, col_b = st.columns(2)
        with col_a:
            if st.button("Save Reply as DOCX", use_container_width=True, key="reply_docx"):
                path = report_service.generate_docx(
                    "Smart Reply",
                    st.session_state.reply_result,
                    metadata={"tone": tone},
                )
                st.success(f"Saved: {path.name}")
        with col_b:
            if st.button("Save Reply as PDF", use_container_width=True, key="reply_pdf"):
                path = report_service.generate_pdf(
                    "Smart Reply",
                    st.session_state.reply_result,
                    metadata={"tone": tone},
                )
                st.success(f"Saved: {path.name}")
