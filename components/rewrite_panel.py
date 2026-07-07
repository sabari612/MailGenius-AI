"""One-click rewrite panel component."""

import streamlit as st

from components.email_preview import render_email_output
from services.rewrite_service import RewriteService


def render_rewrite_panel(email_text: str, key: str = "rewrite") -> None:
    """Render rewrite style buttons and output."""
    if not email_text.strip():
        st.info("Enter email text to use the rewrite panel.")
        return

    rewrite_svc = RewriteService(st.session_state.get("llm_service"))
    st.subheader("Rewrite Panel")

    cols = st.columns(3)
    styles = list(RewriteService.STYLES.items())
    for idx, (style_key, style_label) in enumerate(styles):
        with cols[idx % 3]:
            if st.button(style_label, key=f"{key}_{style_key}", use_container_width=True):
                with st.spinner(f"Rewriting ({style_label})..."):
                    result = rewrite_svc.rewrite(email_text, style_key)
                    st.session_state[f"{key}_result"] = result
                    st.session_state[f"{key}_style"] = style_label

    if f"{key}_result" in st.session_state:
        st.markdown(f"**{st.session_state.get(f'{key}_style', 'Rewritten')} Version:**")
        render_email_output(st.session_state[f"{key}_result"])
