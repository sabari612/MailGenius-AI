"""History page."""

import streamlit as st

from components.ui_helpers import empty_state, page_header
from services.history_service import HistoryService


def render_history_page(history_service: HistoryService) -> None:
    """Render the operation history page."""
    page_header("History", "Browse and manage your email operation history.")

    entries = history_service.get_all(limit=100)

    col1, col2, col3 = st.columns(3)
    with col1:
        filter_op = st.selectbox(
            "Filter by operation",
            options=["All"] + sorted({e.operation for e in entries}),
        )
    with col2:
        st.metric("Total Entries", len(entries))
    with col3:
        if st.button("Clear All History", type="secondary"):
            history_service.clear_all()
            st.rerun()

    if filter_op != "All":
        entries = [e for e in entries if e.operation == filter_op]

    if not entries:
        empty_state("No History Yet", "Your email operations will appear here after you use the assistant.")
        return

    for entry in entries:
        with st.expander(
            f"[{entry.operation.upper()}] {entry.timestamp[:19].replace('T', ' ')} - "
            f"{entry.input_summary[:60]}"
        ):
            st.caption(f"ID: {entry.id}")
            if entry.metadata:
                st.json(entry.metadata)
            st.text_area(
                "Output",
                value=entry.output_content,
                height=200,
                key=f"history_{entry.id}",
                disabled=True,
            )
            if st.button("Delete", key=f"delete_{entry.id}"):
                history_service.delete_entry(entry.id)
                st.rerun()
