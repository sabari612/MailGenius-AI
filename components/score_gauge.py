"""Score gauge and progress visualization components."""

import plotly.graph_objects as go
import streamlit as st

from utils.constants import COLOR_PALETTE


def score_color(score: int) -> str:
    """Return color based on score value."""
    if score >= 90:
        return COLOR_PALETTE["success"]
    if score >= 75:
        return COLOR_PALETTE["primary"]
    if score >= 60:
        return COLOR_PALETTE["warning"]
    return COLOR_PALETTE["danger"]


def render_score_gauge(label: str, score: int, explanation: str = "") -> None:
    """Render a circular gauge for a single score."""
    color = score_color(score)
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score,
        title={"text": label, "font": {"size": 14}},
        number={"suffix": "%", "font": {"size": 24, "color": color}},
        gauge={
            "axis": {"range": [0, 100], "tickwidth": 1},
            "bar": {"color": color},
            "bgcolor": "white",
            "borderwidth": 0,
            "steps": [
                {"range": [0, 60], "color": "#FEE2E2"},
                {"range": [60, 75], "color": "#FEF3C7"},
                {"range": [75, 90], "color": "#DBEAFE"},
                {"range": [90, 100], "color": "#D1FAE5"},
            ],
            "threshold": {"line": {"color": color, "width": 2}, "value": score},
        },
    ))
    fig.update_layout(
        height=200, margin=dict(t=40, b=10, l=20, r=20),
        paper_bgcolor="rgba(0,0,0,0)",
    )
    st.plotly_chart(fig, use_container_width=True, key=f"gauge_{label}_{score}")
    if explanation:
        st.caption(explanation)


def render_score_grid(scores: list[tuple[str, int, str]]) -> None:
    """Render a grid of score gauges."""
    cols = st.columns(min(len(scores), 3))
    for idx, (label, score, explanation) in enumerate(scores):
        with cols[idx % len(cols)]:
            render_score_gauge(label, score, explanation)


def render_progress_bar(label: str, score: int, tip: str = "") -> None:
    """Render a horizontal progress bar score."""
    color = score_color(score)
    st.markdown(
        f"""
        <div style="margin-bottom: 1rem;">
            <div style="display:flex; justify-content:space-between; margin-bottom:4px;">
                <span style="font-weight:600; color:{COLOR_PALETTE['text']};">{label}</span>
                <span style="font-weight:700; color:{color};">{score}%</span>
            </div>
            <div style="background:{COLOR_PALETTE['border']}; border-radius:8px; height:10px;">
                <div style="background:{color}; width:{score}%; height:10px; border-radius:8px;"></div>
            </div>
            {f'<p style="font-size:0.8rem; color:{COLOR_PALETTE["text_muted"]}; margin-top:4px;">{tip}</p>' if tip else ''}
        </div>
        """,
        unsafe_allow_html=True,
    )
