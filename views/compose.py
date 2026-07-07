"""Compose email page."""

import streamlit as st

from components.email_preview import render_email_output
from services.email_service import EmailService
from services.history_service import HistoryEntry, HistoryService
from services.report_service import ReportService
from utils.constants import EMAIL_TONES, EMAIL_TYPES
from utils.file_utils import list_text_files, read_text_file
from utils.config import get_config


def render_compose_page(
    email_service: EmailService,
    history_service: HistoryService,
    report_service: ReportService,
) -> None:
    """Render the email composition page."""
    st.title("Compose Email")
    st.markdown("Generate professional emails tailored to your purpose and audience.")

    config = get_config()
    sample_files = list_text_files(config.sample_emails_dir)

    col_form, col_samples = st.columns([2, 1])

    with col_samples:
        st.subheader("Sample Templates")
        if sample_files:
            selected_sample = st.selectbox(
                "Load sample context",
                options=["None"] + [f.stem.replace("_", " ").title() for f in sample_files],
            )
            sample_context = ""
            if selected_sample != "None":
                idx = [f.stem.replace("_", " ").title() for f in sample_files].index(selected_sample)
                sample_context = read_text_file(sample_files[idx])
                st.text_area("Sample preview", value=sample_context, height=150, disabled=True)
        else:
            sample_context = ""
            st.caption("No sample emails available.")

    with col_form:
        with st.form("compose_form", clear_on_submit=False):
            purpose = st.text_input("Email Purpose", placeholder="Request a project deadline extension")
            recipient = st.text_input("Recipient", placeholder="Project Manager")
            col1, col2 = st.columns(2)
            with col1:
                tone = st.selectbox("Tone", EMAIL_TONES)
            with col2:
                email_type = st.selectbox("Email Type", EMAIL_TYPES)
            key_points = st.text_area(
                "Key Points",
                placeholder="- Need 1 week extension\n- Project is 80% complete\n- New deadline: March 15",
                height=120,
            )
            additional_context = st.text_area(
                "Additional Context (optional)",
                value=sample_context if sample_files else "",
                height=80,
            )
            submitted = st.form_submit_button("Generate Email", type="primary", use_container_width=True)

    if submitted:
        if not purpose.strip() or not key_points.strip():
            st.error("Purpose and Key Points are required.")
            return

        with st.spinner("Generating your email..."):
            try:
                result = email_service.compose(
                    purpose=purpose,
                    recipient=recipient,
                    tone=tone,
                    email_type=email_type,
                    key_points=key_points,
                    additional_context=additional_context,
                )
                st.session_state.compose_result = result.content
                history_service.add_entry(
                    HistoryEntry.create(
                        operation="compose",
                        input_summary=f"{purpose[:100]} -> {recipient}",
                        output_content=result.content,
                        metadata=result.metadata,
                    )
                )
            except Exception as exc:
                st.error(f"Generation failed: {exc}")
                return

    if "compose_result" in st.session_state:
        st.markdown("---")
        st.subheader("Generated Email")
        render_email_output(st.session_state.compose_result)

        col_a, col_b, col_c = st.columns(3)
        with col_a:
            if st.button("Save as DOCX", use_container_width=True):
                path = report_service.generate_docx(
                    "Composed Email",
                    st.session_state.compose_result,
                    metadata={"tone": tone, "type": email_type},
                )
                st.success(f"Saved: {path.name}")
        with col_b:
            if st.button("Save as PDF", use_container_width=True):
                path = report_service.generate_pdf(
                    "Composed Email",
                    st.session_state.compose_result,
                    metadata={"tone": tone, "type": email_type},
                )
                st.success(f"Saved: {path.name}")
        with col_c:
            if st.button("Generate Subject Lines", use_container_width=True):
                with st.spinner("Generating subject lines..."):
                    subject_result = email_service.generate_subject_lines(
                        st.session_state.compose_result
                    )
                    st.session_state.subject_lines = subject_result.content

        if "subject_lines" in st.session_state:
            st.subheader("Subject Line Suggestions")
            st.markdown(
                f'<div class="email-preview">{st.session_state.subject_lines}</div>',
                unsafe_allow_html=True,
            )
