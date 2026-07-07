"""Enhanced dashboard page with advanced analytics."""

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from components.dashboard_cards import render_metric_card
from components.ui_helpers import empty_state, page_header, section_divider
from services.analytics_service import AnalyticsService
from services.history_service import HistoryService
from utils.constants import COLOR_PALETTE


def render_dashboard_page(
    history_service: HistoryService,
    analytics_service: AnalyticsService,
) -> None:
    """Render enhanced analytics dashboard."""
    page_header(
        "Dashboard",
        "Real-time insights into your AI email assistant performance.",
    )

    history_stats = history_service.get_statistics()
    analytics = analytics_service.get_dashboard_metrics()
    st.session_state.dashboard_stats = history_stats

    row1 = st.columns(5)
    metrics = [
        ("Emails Today", analytics.get("emails_today", 0), "Generated today"),
        ("Avg AI Score", f"{analytics.get('avg_ai_score', 0)}%", "Quality average"),
        ("Top Tone", analytics.get("most_used_tone", "N/A"), "Most used"),
        ("Avg Response", f"{analytics.get('avg_response_time_ms', 0)}ms", "AI latency"),
        ("Exports", analytics.get("export_count", 0), "Reports exported"),
    ]
    for col, (label, value, sub) in zip(row1, metrics):
        with col:
            render_metric_card(label, value, sub)

    st.markdown("---")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Weekly Activity")
        weekly = analytics.get("weekly_activity", [])
        if weekly:
            fig = go.Figure(data=[
                go.Scatter(
                    x=[w["day"] for w in weekly],
                    y=[w["count"] for w in weekly],
                    mode="lines+markers",
                    line=dict(color=COLOR_PALETTE["primary"], width=3),
                    marker=dict(size=8),
                    fill="tozeroy",
                    fillcolor="rgba(37, 99, 235, 0.1)",
                )
            ])
            fig.update_layout(
                xaxis_title="Date", yaxis_title="Operations",
                height=350, margin=dict(t=20, b=20, l=20, r=20),
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            empty_state("No Activity Yet", "Weekly activity chart will populate as you use the assistant.")

    with col2:
        st.subheader("Operations Breakdown")
        breakdown = analytics.get("operation_breakdown", {})
        if not breakdown:
            breakdown = {k: v for k, v in history_stats.items() if k != "total" and v > 0}
        if breakdown:
            fig_pie = px.pie(
                values=list(breakdown.values()),
                names=[k.replace("_", " ").title() for k in breakdown.keys()],
                hole=0.45,
                color_discrete_sequence=[
                    COLOR_PALETTE["primary"], COLOR_PALETTE["success"],
                    COLOR_PALETTE["warning"], "#8B5CF6", COLOR_PALETTE["secondary"],
                ],
            )
            fig_pie.update_layout(
                height=350, margin=dict(t=20, b=20, l=20, r=20),
                paper_bgcolor="rgba(0,0,0,0)",
            )
            st.plotly_chart(fig_pie, use_container_width=True)
        else:
            empty_state("No Operations Yet", "Start using features to see operation breakdown.")

    section_divider()
    st.subheader("Recent Activity")
    recent = history_service.get_all(limit=5)
    if recent:
        for entry in recent:
            with st.expander(
                f"{entry.operation.replace('_', ' ').title()} - "
                f"{entry.timestamp[:19].replace('T', ' ')}"
            ):
                st.caption(entry.input_summary)
                st.text(entry.output_content[:400] + ("..." if len(entry.output_content) > 400 else ""))
    else:
        empty_state("No Recent Activity", "Try the AI Assistant or Email Studio to get started.")
