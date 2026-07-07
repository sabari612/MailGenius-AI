"""Email tone analysis page."""

import re

import plotly.graph_objects as go
import streamlit as st

from services.email_service import EmailService
from services.history_service import HistoryEntry, HistoryService
from utils.constants import COLOR_PALETTE, EMAIL_TONES
from utils.config import get_config
from utils.file_utils import list_text_files, read_text_file


def _parse_scores(analysis: str) -> dict[str, float]:
    """Extract numeric scores from analysis text."""
    scores: dict[str, float] = {}
    patterns = {
        "Clarity": r"Clarity Score:\s*(\d+(?:\.\d+)?)",
        "Professionalism": r"Professionalism Score:\s*(\d+(?:\.\d+)?)",
    }
    for label, pattern in patterns.items():
        match = re.search(pattern, analysis, re.IGNORECASE)
        if match:
            scores[label] = float(match.group(1))
    return scores


def render_analyze_page(
    email_service: EmailService,
    history_service: HistoryService,
) -> None:
    """Render the tone analysis page."""
    st.title("Analyze Tone")
    st.markdown("Evaluate email tone, sentiment, and professionalism with AI-powered insights.")

    config = get_config()
    sample_files = list_text_files(config.sample_emails_dir)

    with st.expander("Load Sample Email", expanded=False):
        if sample_files:
            sample_names = [f.stem.replace("_", " ").title() for f in sample_files]
            selected = st.selectbox("Choose sample", sample_names, key="analyze_sample")
            if st.button("Load Sample", key="load_analyze_sample"):
                idx = sample_names.index(selected)
                st.session_state.analyze_email = read_text_file(sample_files[idx])

    email_content = st.text_area(
        "Email Content",
        value=st.session_state.get("analyze_email", ""),
        placeholder="Paste the email to analyze...",
        height=200,
    )

    col1, col2 = st.columns(2)
    with col1:
        analyze_clicked = st.button("Analyze Tone", type="primary", use_container_width=True)
    with col2:
        target_tone = st.selectbox("Improve to Tone", EMAIL_TONES, key="improve_tone")

    improve_clicked = st.button("Improve Email", use_container_width=True)

    if analyze_clicked:
        if not email_content.strip():
            st.error("Email content is required.")
            return
        with st.spinner("Analyzing..."):
            try:
                result = email_service.analyze_tone(email_content)
                st.session_state.analyze_result = result.content
                st.session_state.analyze_scores = _parse_scores(result.content)
                history_service.add_entry(
                    HistoryEntry.create(
                        operation="analyze",
                        input_summary=email_content[:200],
                        output_content=result.content,
                    )
                )
            except Exception as exc:
                st.error(f"Analysis failed: {exc}")

    if improve_clicked:
        if not email_content.strip():
            st.error("Email content is required.")
            return
        with st.spinner("Improving email..."):
            try:
                result = email_service.improve(email_content, target_tone)
                st.session_state.improve_result = result.content
                history_service.add_entry(
                    HistoryEntry.create(
                        operation="analyze",
                        input_summary=f"Improve to {target_tone}",
                        output_content=result.content,
                        metadata={"target_tone": target_tone},
                    )
                )
            except Exception as exc:
                st.error(f"Improvement failed: {exc}")

    if "analyze_result" in st.session_state:
        st.markdown("---")
        col_text, col_chart = st.columns([3, 2])

        with col_text:
            st.subheader("Analysis Results")
            st.markdown(
                f'<div class="email-preview">{st.session_state.analyze_result}</div>',
                unsafe_allow_html=True,
            )

        with col_chart:
            scores = st.session_state.get("analyze_scores", {})
            if scores:
                st.subheader("Quality Scores")
                fig = go.Figure(
                    data=[
                        go.Bar(
                            x=list(scores.keys()),
                            y=list(scores.values()),
                            marker_color=[
                                COLOR_PALETTE["primary"],
                                COLOR_PALETTE["success"],
                            ],
                            text=[f"{v}/10" for v in scores.values()],
                            textposition="auto",
                        )
                    ]
                )
                fig.update_layout(
                    yaxis=dict(range=[0, 10], title="Score"),
                    margin=dict(t=20, b=20, l=20, r=20),
                    height=300,
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                )
                st.plotly_chart(fig, use_container_width=True)

    if "improve_result" in st.session_state:
        st.markdown("---")
        st.subheader("Improved Email")
        st.markdown(
            f'<div class="email-preview">{st.session_state.improve_result}</div>',
            unsafe_allow_html=True,
        )
