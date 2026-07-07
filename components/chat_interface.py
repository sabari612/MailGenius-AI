"""AI assistant chat interface component."""

import streamlit as st


def render_chat_interface(
    on_send,
    history_key: str = "chat_history",
    placeholder: str = "What would you like to do?",
) -> None:
    """Render conversational chat UI."""
    if history_key not in st.session_state:
        st.session_state[history_key] = []

    st.markdown(
        """
        <div style="background:#F1F5F9; border-radius:12px; padding:1rem; margin-bottom:1rem;">
            <p style="margin:0; color:#64748B; font-size:0.9rem;">
                Try: "Write an apology email" | "Reply politely" | "Translate to Spanish" | "Make this shorter"
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    for msg in st.session_state[history_key]:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    if prompt := st.chat_input(placeholder):
        st.session_state[history_key].append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                response = on_send(prompt, st.session_state[history_key][:-1])
            st.markdown(response)
            st.session_state[history_key].append({"role": "assistant", "content": response})

    if st.session_state[history_key]:
        if st.button("Clear Conversation", key=f"clear_{history_key}"):
            st.session_state[history_key] = []
            st.rerun()
