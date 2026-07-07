"""AI Writing Coach page."""

import streamlit as st

from components.score_gauge import render_score_grid
from components.ui_helpers import page_header, show_error
from services.analytics_service import AnalyticsService
from services.history_service import HistoryEntry, HistoryService
from services.writing_coach_service import WritingCoachService


def render_writing_coach_page(
    coach_service: WritingCoachService,
    history_service: HistoryService,
    analytics_service: AnalyticsService,
) -> None:
    """Render AI writing coach with detailed scores."""
    page_header(
        "AI Writing Coach",
        "Detailed scores on professionalism, clarity, grammar, confidence, and politeness.",
    )

    email = st.text_area(
        "Paste your email draft",
        height=220,
        placeholder="Dear Team,\n\nI wanted to follow up on...",
    )

    if st.button("Analyze Writing", type="primary", use_container_width=True):
        if not email.strip():
            show_error("Email content is required.")
            return

        with st.spinner("Coaching analysis in progress..."):
            with analytics_service.track("writing_coach") as ctx:
                result = coach_service.analyze(email)
                avg = coach_service.average_score(result)
                ctx["ai_score"] = avg
            history_service.add_entry(HistoryEntry.create(
                "writing_coach", email[:100], result.overall_summary,
            ))

        st.markdown("---")
        st.subheader("Your Scores")

        score_tuples = [(s.name, s.score, s.explanation) for s in result.scores]
        render_score_grid(score_tuples)

        if result.overall_summary:
            st.subheader("Coach Summary")
            st.markdown(
                f'<div class="email-preview">{result.overall_summary}</div>',
                unsafe_allow_html=True,
            )

        if result.top_improvements:
            st.subheader("Top Improvements")
            for idx, tip in enumerate(result.top_improvements, 1):
                st.markdown(f"{idx}. {tip}")
