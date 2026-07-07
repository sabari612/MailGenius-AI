"""Custom CSS styling for MailGenius AI."""

import streamlit as st

from utils.constants import COLOR_PALETTE


def apply_custom_styles() -> None:
    """Inject custom CSS for modern enterprise UI styling."""
    st.markdown(
        f"""
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

            html, body, [class*="css"] {{
                font-family: 'Inter', 'Segoe UI', system-ui, sans-serif;
            }}

            .main .block-container {{
                padding-top: 1.5rem;
                padding-bottom: 2.5rem;
                max-width: 1200px;
                animation: fadeIn 0.35s ease-out;
            }}

            @keyframes fadeIn {{
                from {{ opacity: 0; transform: translateY(6px); }}
                to {{ opacity: 1; transform: translateY(0); }}
            }}

            @keyframes shimmer {{
                0% {{ background-position: -200% 0; }}
                100% {{ background-position: 200% 0; }}
            }}

            section[data-testid="stSidebar"] {{
                background: linear-gradient(180deg, #FFFFFF 0%, #F8FAFC 100%);
                border-right: 1px solid {COLOR_PALETTE["border"]};
            }}

            h1, h2, h3 {{
                color: {COLOR_PALETTE["text"]};
                letter-spacing: -0.02em;
            }}

            .page-header {{
                margin-bottom: 1.75rem;
            }}

            .page-title {{
                font-size: 2rem;
                font-weight: 700;
                margin: 0;
                color: {COLOR_PALETTE["text"]};
            }}

            .page-subtitle {{
                color: {COLOR_PALETTE["text_muted"]};
                font-size: 1rem;
                margin: 0.5rem 0 0 0;
                line-height: 1.6;
            }}

            .metric-card {{
                background: {COLOR_PALETTE["surface"]};
                border: 1px solid {COLOR_PALETTE["border"]};
                border-radius: 14px;
                padding: 1.35rem 1.5rem;
                box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
                transition: box-shadow 0.25s ease, transform 0.25s ease;
            }}

            .metric-card:hover {{
                box-shadow: 0 8px 24px rgba(15, 23, 42, 0.08);
                transform: translateY(-1px);
            }}

            .metric-label {{
                font-size: 0.82rem;
                color: {COLOR_PALETTE["text_muted"]};
                font-weight: 500;
                margin-bottom: 0.35rem;
                text-transform: uppercase;
                letter-spacing: 0.04em;
            }}

            .metric-value {{
                font-size: 1.85rem;
                font-weight: 700;
                color: {COLOR_PALETTE["primary"]};
            }}

            .metric-sub {{
                font-size: 0.8rem;
                color: {COLOR_PALETTE["secondary"]};
                margin-top: 0.35rem;
            }}

            .email-preview {{
                background: {COLOR_PALETTE["background"]};
                border: 1px solid {COLOR_PALETTE["border"]};
                border-radius: 14px;
                padding: 1.5rem 1.75rem;
                line-height: 1.7;
                white-space: pre-wrap;
                font-size: 0.95rem;
            }}

            .email-subject {{
                font-weight: 600;
                color: {COLOR_PALETTE["text"]};
                margin-bottom: 1rem;
                padding-bottom: 0.85rem;
                border-bottom: 1px solid {COLOR_PALETTE["border"]};
            }}

            .brand-header {{
                padding: 0.75rem 0 1.25rem 0;
                border-bottom: 1px solid {COLOR_PALETTE["border"]};
                margin-bottom: 0.75rem;
            }}

            .brand-title {{
                font-size: 1.3rem;
                font-weight: 700;
                color: {COLOR_PALETTE["primary"]};
                margin: 0;
            }}

            .brand-subtitle {{
                font-size: 0.78rem;
                color: {COLOR_PALETTE["text_muted"]};
                margin: 0.3rem 0 0 0;
            }}

            .section-divider {{
                border-top: 1px solid {COLOR_PALETTE["border"]};
                margin: 1.25rem 0;
            }}

            .empty-state {{
                text-align: center;
                padding: 3rem 2rem;
                background: {COLOR_PALETTE["background"]};
                border: 1px dashed {COLOR_PALETTE["border"]};
                border-radius: 14px;
                margin: 1rem 0;
            }}

            .empty-state h3 {{
                margin: 0.5rem 0;
                font-size: 1.1rem;
            }}

            .empty-state p {{
                color: {COLOR_PALETTE["text_muted"]};
                margin: 0;
                font-size: 0.92rem;
            }}

            .empty-icon {{
                font-size: 2rem;
                margin-bottom: 0.5rem;
                opacity: 0.5;
            }}

            .alert {{
                padding: 0.85rem 1.1rem;
                border-radius: 10px;
                margin: 0.75rem 0;
                font-size: 0.92rem;
                font-weight: 500;
            }}

            .alert-success {{
                background: #ECFDF5;
                color: #065F46;
                border: 1px solid #A7F3D0;
            }}

            .alert-error {{
                background: #FEF2F2;
                color: #991B1B;
                border: 1px solid #FECACA;
            }}

            .alert-info {{
                background: #EFF6FF;
                color: #1E40AF;
                border: 1px solid #BFDBFE;
            }}

            .skeleton-card {{
                background: {COLOR_PALETTE["surface"]};
                border: 1px solid {COLOR_PALETTE["border"]};
                border-radius: 12px;
                padding: 1.25rem;
                margin-bottom: 0.75rem;
            }}

            .skeleton-line {{
                height: 12px;
                border-radius: 6px;
                margin-bottom: 0.65rem;
                background: linear-gradient(90deg, #E2E8F0 25%, #F1F5F9 50%, #E2E8F0 75%);
                background-size: 200% 100%;
                animation: shimmer 1.5s infinite;
            }}

            .skeleton-line.wide {{ width: 90%; }}
            .skeleton-line.medium {{ width: 65%; }}
            .skeleton-line.short {{ width: 40%; }}

            .stButton > button {{
                border-radius: 10px;
                font-weight: 500;
                transition: all 0.2s ease;
            }}

            .stButton > button[kind="primary"] {{
                background-color: {COLOR_PALETTE["primary"]};
                border-color: {COLOR_PALETTE["primary"]};
            }}

            .stButton > button[kind="primary"]:hover {{
                background-color: {COLOR_PALETTE["primary_dark"]};
                border-color: {COLOR_PALETTE["primary_dark"]};
                box-shadow: 0 4px 12px rgba(37, 99, 235, 0.25);
            }}

            section[data-testid="stSidebar"] .stButton > button {{
                text-align: left;
                font-size: 0.86rem;
                padding: 0.45rem 0.85rem;
                margin-bottom: 3px;
                border-radius: 8px;
            }}

            section[data-testid="stSidebar"] .stButton > button[kind="primary"] {{
                background-color: {COLOR_PALETTE["primary"]};
                color: white;
            }}

            .stTextArea textarea, .stTextInput input {{
                border-radius: 10px;
                border-color: {COLOR_PALETTE["border"]};
            }}

            .stTabs [data-baseweb="tab-list"] {{
                gap: 0.5rem;
            }}

            .stTabs [data-baseweb="tab"] {{
                border-radius: 8px 8px 0 0;
                padding: 0.5rem 1rem;
            }}

            div[data-testid="stSpinner"] > div {{
                border-top-color: {COLOR_PALETTE["primary"]} !important;
            }}

            #MainMenu {{visibility: hidden;}}
            footer {{visibility: hidden;}}
        </style>
        """,
        unsafe_allow_html=True,
    )
