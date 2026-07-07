"""Reusable UI helpers for enterprise-quality UX."""

import streamlit as st



def page_header(title: str, subtitle: str = "") -> None:
    """Render consistent page header with optional subtitle."""
    st.markdown(
        f"""
        <div class="page-header">
            <h1 class="page-title">{title}</h1>
            {f'<p class="page-subtitle">{subtitle}</p>' if subtitle else ''}
        </div>
        """,
        unsafe_allow_html=True,
    )


def empty_state(title: str, message: str, icon: str = "") -> None:
    """Render a polished empty state placeholder."""
    icon_html = f'<div class="empty-icon">{icon}</div>' if icon else ""
    st.markdown(
        f"""
        <div class="empty-state">
            {icon_html}
            <h3>{title}</h3>
            <p>{message}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def show_success(message: str) -> None:
    """Display a styled success notification."""
    st.markdown(
        f'<div class="alert alert-success">{message}</div>',
        unsafe_allow_html=True,
    )


def show_error(message: str) -> None:
    """Display a styled error notification."""
    st.markdown(
        f'<div class="alert alert-error">{message}</div>',
        unsafe_allow_html=True,
    )


def show_info(message: str) -> None:
    """Display a styled info notification."""
    st.markdown(
        f'<div class="alert alert-info">{message}</div>',
        unsafe_allow_html=True,
    )


def loading_spinner(label: str = "Processing..."):
    """Return a styled spinner context manager."""
    return st.spinner(label)


def skeleton_loader(count: int = 3) -> None:
    """Render skeleton loading placeholders."""
    for _ in range(count):
        st.markdown(
            """
            <div class="skeleton-card">
                <div class="skeleton-line wide"></div>
                <div class="skeleton-line medium"></div>
                <div class="skeleton-line short"></div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def section_divider() -> None:
    """Render a subtle section divider."""
    st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
