"""Meeting extraction page."""

import streamlit as st

from components.ui_helpers import page_header, show_error
from services.analytics_service import AnalyticsService
from services.history_service import HistoryEntry, HistoryService
from services.meeting_extractor_service import MeetingExtractorService


def render_meeting_page(
    meeting_service: MeetingExtractorService,
    history_service: HistoryService,
    analytics_service: AnalyticsService,
) -> None:
    """Render meeting extractor page."""
    page_header(
        "Meeting Extractor",
        "Extract dates, times, participants, action items, and deadlines from emails.",
    )

    sample = (
        "Hi Team,\n\nMeeting tomorrow at 3 PM.\n\nBring reports.\n"
        "John will present.\n\nThanks,\nManager"
    )
    email = st.text_area("Email content", value=sample, height=200)

    if st.button("Extract Meeting Details", type="primary", use_container_width=True):
        if not email.strip():
            show_error("Email content is required.")
            return

        with st.spinner("Extracting..."):
            with analytics_service.track("meeting_extractor") as ctx:
                result = meeting_service.extract(email)
                ctx["ai_score"] = 92.0
            history_service.add_entry(HistoryEntry.create(
                "meeting_extractor", email[:100], result.summary,
            ))

        st.markdown("---")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Date", result.date or "Not found")
        with col2:
            st.metric("Time", result.time or "Not found")
        with col3:
            st.metric("Location", result.location or "Not specified")

        if result.participants:
            st.subheader("Participants")
            st.write(", ".join(result.participants))

        if result.action_items:
            st.subheader("Action Items")
            for item in result.action_items:
                assignee = f" ({item.assignee})" if item.assignee else ""
                deadline = f" - Due: {item.deadline}" if item.deadline else ""
                st.markdown(f"- **{item.task}**{assignee}{deadline}")

        if result.deadlines:
            st.subheader("Deadlines")
            for dl in result.deadlines:
                st.markdown(f"- {dl}")

        if result.summary:
            st.subheader("Summary")
            st.markdown(
                f'<div class="email-preview">{result.summary}</div>',
                unsafe_allow_html=True,
            )
