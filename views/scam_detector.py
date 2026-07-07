"""Scam and phishing detection page."""

import plotly.graph_objects as go
import streamlit as st

from components.ui_helpers import page_header, show_error
from services.analytics_service import AnalyticsService
from services.history_service import HistoryEntry, HistoryService
from services.scam_detector_service import ScamDetectorService
from utils.constants import COLOR_PALETTE


def render_scam_detector_page(
    scam_service: ScamDetectorService,
    history_service: HistoryService,
    analytics_service: AnalyticsService,
) -> None:
    """Render fake email detector page."""
    page_header(
        "Fake Email Detector",
        "Detect phishing links, urgency tricks, suspicious domains, and social engineering.",
    )

    email = st.text_area(
        "Paste suspicious email",
        height=220,
        placeholder="Paste the email you suspect might be a scam...",
    )

    if st.button("Analyze for Scams", type="primary", use_container_width=True):
        if not email.strip():
            show_error("Email content is required.")
            return

        with st.spinner("Running fraud analysis..."):
            with analytics_service.track("scam_detector") as ctx:
                result = scam_service.analyze(email)
                ctx["ai_score"] = max(0, 100 - result.scam_probability)
            history_service.add_entry(HistoryEntry.create(
                "scam_detector", email[:100], result.verdict,
            ))

        st.markdown("---")
        col1, col2 = st.columns([1, 2])

        with col1:
            risk_color = (
                COLOR_PALETTE["danger"] if result.risk_level == "High"
                else COLOR_PALETTE["warning"] if result.risk_level == "Medium"
                else COLOR_PALETTE["success"]
            )
            fig = go.Figure(go.Indicator(
                mode="gauge+number",
                value=result.scam_probability,
                title={"text": "Scam Probability"},
                number={"suffix": "%", "font": {"color": risk_color}},
                gauge={
                    "axis": {"range": [0, 100]},
                    "bar": {"color": risk_color},
                    "steps": [
                        {"range": [0, 30], "color": "#D1FAE5"},
                        {"range": [30, 60], "color": "#FEF3C7"},
                        {"range": [60, 100], "color": "#FEE2E2"},
                    ],
                },
            ))
            fig.update_layout(height=250, margin=dict(t=40, b=10, l=20, r=20))
            st.plotly_chart(fig, use_container_width=True)
            st.metric("Risk Level", result.risk_level)

        with col2:
            st.subheader("Verdict")
            st.markdown(
                f'<div class="email-preview">{result.verdict}</div>',
                unsafe_allow_html=True,
            )

        if result.indicators:
            st.subheader("Detected Indicators")
            for ind in result.indicators:
                st.markdown(f"**{ind.category}** ({ind.severity}): {ind.detail}")

        if result.phishing_links:
            st.subheader("Phishing Links")
            for link in result.phishing_links:
                st.error(f"{link.get('url', 'Unknown')}: {link.get('reason', '')}")

        if result.recommendations:
            st.subheader("Recommendations")
            for rec in result.recommendations:
                st.markdown(f"- {rec}")
