"""Email Studio - compose with live quality meter, rewrite, and smart replies."""

import streamlit as st

from components.email_preview import render_email_output
from components.quality_meter import render_quality_meter
from components.rewrite_panel import render_rewrite_panel
from components.ui_helpers import page_header, show_error
from services.analytics_service import AnalyticsService
from services.email_service import EmailService
from services.history_service import HistoryEntry, HistoryService
from services.report_service import ReportService
from services.rewrite_service import SmartReplyService
from utils.constants import EMAIL_TONES, EMAIL_TYPES


def render_studio_page(
    email_service: EmailService,
    history_service: HistoryService,
    report_service: ReportService,
    analytics_service: AnalyticsService,
) -> None:
    """Render all-in-one email studio."""
    page_header(
        "Email Studio",
        "Compose emails with live quality scoring, one-click rewrites, and Smart Reply suggestions.",
    )

    tab_compose, tab_quality, tab_rewrite, tab_smart = st.tabs([
        "Compose", "Quality Meter", "Rewrite Panel", "Smart Reply",
    ])

    with tab_compose:
        purpose = st.text_input("Purpose", placeholder="Request a meeting")
        recipient = st.text_input("Recipient", placeholder="Team Lead")
        col1, col2 = st.columns(2)
        with col1:
            tone = st.selectbox("Tone", EMAIL_TONES, key="studio_tone")
        with col2:
            email_type = st.selectbox("Type", EMAIL_TYPES, key="studio_type")
        key_points = st.text_area("Key Points", height=100)
        st.text_area("Draft (optional - for quality preview)", height=120, key="studio_draft")

        if st.button("Generate Email", type="primary", use_container_width=True):
            if not purpose.strip():
                show_error("Purpose is required.")
            else:
                with st.spinner("Generating..."):
                    with analytics_service.track("compose", tone=tone) as ctx:
                        result = email_service.compose(
                            purpose, recipient, tone, email_type, key_points,
                        )
                        ctx["ai_score"] = 88.0
                    st.session_state.studio_result = result.content
                    history_service.add_entry(HistoryEntry.create(
                        "compose", purpose[:100], result.content, result.metadata,
                    ))
        if "studio_result" in st.session_state:
            render_email_output(st.session_state.studio_result)

    with tab_quality:
        live_text = st.text_area(
            "Type your email for live scoring",
            value=st.session_state.get("studio_draft", ""),
            height=200,
            key="quality_live_text",
        )
        if st.button("Score Email", use_container_width=True):
            render_quality_meter(live_text, key="studio_quality")

    with tab_rewrite:
        rewrite_text = st.text_area(
            "Email to rewrite",
            value=st.session_state.get("studio_result", ""),
            height=200,
            key="rewrite_input",
        )
        render_rewrite_panel(rewrite_text, key="studio_rewrite")

    with tab_smart:
        st.markdown("Generate three reply variants: Friendly, Professional, and Short.")
        original = st.text_area("Original email", height=180, key="smart_reply_input")
        intent = st.text_input("Reply intent", value="Respond appropriately")
        if st.button("Generate Smart Replies", type="primary", use_container_width=True):
            if not original.strip():
                st.error("Paste an email to reply to.")
            else:
                with st.spinner("Generating variants..."):
                    with analytics_service.track("smart_reply") as ctx:
                        svc = SmartReplyService(email_service.llm)
                        result = svc.generate_variants(original, intent)
                        ctx["ai_score"] = 90.0
                    for variant in result.variants:
                        st.markdown(f"### {variant.style}")
                        st.markdown(f"**Subject:** {variant.subject}")
                        st.markdown(
                            f'<div class="email-preview">{variant.body}</div>',
                            unsafe_allow_html=True,
                        )
                        st.markdown("---")
