"""Dashboard metric card components."""

import streamlit as st


def render_metric_card(label: str, value: str | int, subtitle: str = "") -> None:
    """Render a styled metric card."""
    subtitle_html = f'<div class="metric-sub">{subtitle}</div>' if subtitle else ""
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            {subtitle_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_stat_row(stats: dict[str, int]) -> None:
    """Render a row of metric cards from statistics dictionary."""
    operation_labels = {
        "total": ("Total Operations", "All time"),
        "compose": ("Composed", "Emails created"),
        "reply": ("Replies", "Smart replies"),
        "summarize": ("Summaries", "Emails summarized"),
        "analyze": ("Analyses", "Tone analyses"),
    }

    cols = st.columns(4)
    display_keys = ["total", "compose", "reply", "summarize"]

    for idx, key in enumerate(display_keys):
        label, subtitle = operation_labels.get(key, (key.title(), ""))
        value = stats.get(key, 0)
        with cols[idx]:
            render_metric_card(label, value, subtitle)
