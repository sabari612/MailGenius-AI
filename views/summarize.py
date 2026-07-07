"""Email summarization page."""

import streamlit as st

from services.email_service import EmailService
from services.history_service import HistoryEntry, HistoryService
from services.report_service import ReportService
from utils.config import get_config
from utils.file_utils import list_text_files, read_text_file


def render_summarize_page(
    email_service: EmailService,
    history_service: HistoryService,
    report_service: ReportService,
) -> None:
    """Render the email summarization page."""
    st.title("Summarize Email")
    st.markdown("Extract key points, action items, and deadlines from lengthy emails.")

    config = get_config()
    sample_files = list_text_files(config.sample_emails_dir)

    with st.expander("Load Sample Email", expanded=False):
        if sample_files:
            sample_names = [f.stem.replace("_", " ").title() for f in sample_files]
            selected = st.selectbox("Choose sample", sample_names, key="summarize_sample")
            if st.button("Load Sample", key="load_summarize_sample"):
                idx = sample_names.index(selected)
                st.session_state.summarize_email = read_text_file(sample_files[idx])
        else:
            st.caption("No sample emails available.")

    email_content = st.text_area(
        "Email Content",
        value=st.session_state.get("summarize_email", ""),
        placeholder="Paste the email content to summarize...",
        height=250,
    )

    summary_length = st.radio(
        "Summary Length",
        options=["short", "medium", "long"],
        format_func=lambda x: x.title(),
        horizontal=True,
    )

    col1, col2 = st.columns(2)
    with col1:
        summarize_clicked = st.button("Summarize", type="primary", use_container_width=True)
    with col2:
        actions_clicked = st.button("Extract Action Items", use_container_width=True)

    if summarize_clicked:
        if not email_content.strip():
            st.error("Email content is required.")
            return
        with st.spinner("Summarizing..."):
            try:
                result = email_service.summarize(email_content, summary_length)
                st.session_state.summarize_result = result.content
                st.session_state.summarize_type = "summary"
                history_service.add_entry(
                    HistoryEntry.create(
                        operation="summarize",
                        input_summary=email_content[:200],
                        output_content=result.content,
                        metadata={"length": summary_length},
                    )
                )
            except Exception as exc:
                st.error(f"Summarization failed: {exc}")

    if actions_clicked:
        if not email_content.strip():
            st.error("Email content is required.")
            return
        with st.spinner("Extracting action items..."):
            try:
                result = email_service.extract_action_items(email_content)
                st.session_state.summarize_result = result.content
                st.session_state.summarize_type = "actions"
                history_service.add_entry(
                    HistoryEntry.create(
                        operation="summarize",
                        input_summary="Action items extraction",
                        output_content=result.content,
                        metadata={"type": "action_items"},
                    )
                )
            except Exception as exc:
                st.error(f"Extraction failed: {exc}")

    if "summarize_result" in st.session_state:
        st.markdown("---")
        result_type = st.session_state.get("summarize_type", "summary")
        title = "Action Items" if result_type == "actions" else "Summary"
        st.subheader(title)
        st.markdown(
            f'<div class="email-preview">{st.session_state.summarize_result}</div>',
            unsafe_allow_html=True,
        )

        if st.button("Export Summary as PDF", use_container_width=True):
            path = report_service.generate_pdf(
                title,
                st.session_state.summarize_result,
            )
            st.success(f"Saved: {path.name}")
