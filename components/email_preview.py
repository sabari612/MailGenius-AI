"""Email output preview component."""

import streamlit as st

from services.email_service import EmailService


def render_email_output(content: str, show_parse: bool = True) -> None:
    """
    Render generated email content in a styled preview box.

    Args:
        content: Raw email content from LLM.
        show_parse: Whether to parse and display subject separately.
    """
    if show_parse:
        subject, body = EmailService.parse_subject_and_body(content)
        if subject:
            st.markdown(
                f"""
                <div class="email-preview">
                    <div class="email-subject">Subject: {subject}</div>
                    {body}
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                f'<div class="email-preview">{content}</div>',
                unsafe_allow_html=True,
            )
    else:
        st.markdown(
            f'<div class="email-preview">{content}</div>',
            unsafe_allow_html=True,
        )


def render_copy_button(content: str, key: str = "copy") -> None:
    """Render content with a copy-friendly text area."""
    st.text_area("Copy content", value=content, height=200, key=f"copy_{key}")
