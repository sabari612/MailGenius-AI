"""Sidebar navigation component."""

import streamlit as st

from utils.constants import APP_NAME, APP_VERSION, PAGE_NAMES, PAGE_SECTIONS


def render_sidebar() -> str:
    """Render grouped sidebar navigation and return selected page key."""
    with st.sidebar:
        st.markdown(
            f"""
            <div class="brand-header">
                <p class="brand-title">{APP_NAME}</p>
                <p class="brand-subtitle">AI Email Assistant v{APP_VERSION}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if "current_page" not in st.session_state:
            st.session_state.current_page = "dashboard"

        selected_page = st.session_state.current_page

        for section, page_keys in PAGE_SECTIONS.items():
            st.markdown(f"**{section}**")
            for key in page_keys:
                label = PAGE_NAMES[key]
                is_active = key == selected_page
                if st.button(
                    label,
                    key=f"nav_{key}",
                    use_container_width=True,
                    type="primary" if is_active else "secondary",
                ):
                    st.session_state.current_page = key
                    selected_page = key
                    st.rerun()

        st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

        stats = st.session_state.get("dashboard_stats", {})
        st.caption(f"Total operations: {stats.get('total', 0)}")

        provider_info = st.session_state.get("model_info", {})
        if provider_info:
            st.caption(f"Provider: {provider_info.get('provider', 'N/A')}")
            st.caption(f"Model: {provider_info.get('model', 'N/A')}")

        gmail_service = st.session_state.get("gmail_service")
        if gmail_service and gmail_service.is_demo_mode:
            st.caption("Gmail: Demo Mode")

    return selected_page
