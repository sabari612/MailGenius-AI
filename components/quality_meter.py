"""Live email quality meter component."""

import streamlit as st

from components.score_gauge import render_progress_bar
from services.rewrite_service import QualityMeterService


def render_quality_meter(email_text: str, key: str = "quality") -> dict:
    """Render live quality scores for email text."""
    if len(email_text.strip()) < 20:
        st.caption("Type at least 20 characters to see live quality scores.")
        return {}

    meter = QualityMeterService(st.session_state.get("llm_service"))
    with st.spinner("Scoring..."):
        scores = meter.score(email_text)

    st.subheader("Email Quality Meter")
    for dimension, data in scores.items():
        render_progress_bar(
            dimension.title(),
            int(data.get("score", 0)),
            str(data.get("tip", "")),
        )
    return scores
