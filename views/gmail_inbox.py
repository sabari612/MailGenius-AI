"""Gmail inbox integration page (demo mode)."""

import streamlit as st

from components.email_preview import render_email_output
from components.ui_helpers import empty_state, page_header, show_error, show_info
from services.analytics_service import AnalyticsService
from services.email_service import EmailService
from services.gmail_service import GmailService
from services.vector_store_service import VectorStoreService


def render_gmail_page(
    gmail_service: GmailService,
    email_service: EmailService,
    vector_store: VectorStoreService,
    analytics_service: AnalyticsService,
) -> None:
    """Render Gmail inbox with AI features using sample emails."""
    page_header(
        "Gmail Inbox",
        "Explore AI-powered inbox features with sample emails. No Google Cloud setup required.",
    )

    col_auth1, col_auth2 = st.columns(2)
    with col_auth1:
        if st.button("Load Demo Inbox", use_container_width=True, type="primary"):
            gmail_service.enable_demo_mode()
            st.session_state.gmail_loaded = True
            st.rerun()

    with col_auth2:
        if gmail_service.is_demo_mode:
            show_info("Demo inbox loaded")
            if st.button("Clear Inbox", use_container_width=True):
                gmail_service.disconnect()
                st.session_state.gmail_loaded = False
                st.rerun()
        else:
            show_info("Click Load Demo Inbox to get started")

    if not st.session_state.get("gmail_loaded") and not gmail_service.is_connected:
        empty_state(
            "Inbox Not Loaded",
            "Click Load Demo Inbox to explore sample emails and AI inbox tools.",
        )
        return

    st.markdown("---")

    tab_inbox, tab_unread, tab_search, tab_ai = st.tabs(
        ["Inbox", "Unread", "Natural Search", "AI Actions"]
    )

    messages = gmail_service.fetch_inbox(max_results=30)
    if messages and vector_store.count() == 0:
        try:
            vector_store.index_batch([
                {"id": m.id, "subject": m.subject, "sender": m.sender,
                 "body": m.body, "category": m.category}
                for m in messages
            ])
        except Exception as exc:
            st.warning(f"Semantic search indexing skipped: {exc}")

    with tab_inbox:
        st.subheader(f"Demo Inbox ({len(messages)} messages)")
        st.caption("Sample emails for testing MailGenius AI features")
        for msg in messages:
            read_label = "" if msg.is_read else " [UNREAD]"
            with st.expander(f"{msg.subject}{read_label} - {msg.sender}"):
                st.text(msg.body[:600])
                if msg.category:
                    st.caption(f"Category: {msg.category} | Priority: {msg.priority}")

    with tab_unread:
        unread = gmail_service.get_unread()
        st.subheader(f"Unread ({len(unread)} messages)")
        if unread:
            if st.button("Summarize All Unread", type="primary"):
                combined = "\n\n---\n\n".join(
                    f"From: {m.sender}\nSubject: {m.subject}\n{m.body}" for m in unread
                )
                with st.spinner("Summarizing..."):
                    try:
                        with analytics_service.track("gmail_summarize") as ctx:
                            result = email_service.summarize(combined, "medium")
                            ctx["ai_score"] = 88.0
                        st.markdown(
                            f'<div class="email-preview">{result.content}</div>',
                            unsafe_allow_html=True,
                        )
                    except Exception as exc:
                        show_error(f"Summarization failed: {exc}. Is Ollama running?")
        else:
            st.caption("No unread messages.")

    with tab_search:
        st.subheader("Natural Language Search")
        st.caption('Try: "Show me all invoices from last month"')
        query = st.text_input("Search query", placeholder="Show me all invoices from last month")
        if st.button("Search", type="primary"):
            results = []
            if "invoice" in query.lower() and "month" in query.lower():
                results = gmail_service.search_invoices_last_month()
            else:
                semantic = vector_store.semantic_search(query, n_results=10)
                if semantic:
                    st.subheader("Semantic Search Results")
                    for match in semantic:
                        st.markdown(
                            f"**{match['subject']}** ({match['relevance']:.0%} match) - "
                            f"From: {match['sender']}"
                        )
                results = gmail_service.search(query)

            st.subheader(f"Found {len(results)} emails")
            for msg in results:
                with st.expander(f"{msg.subject} - {msg.sender}"):
                    st.text(msg.body[:400])

    with tab_ai:
        st.subheader("AI Actions on Selected Email")
        if not messages:
            empty_state("No Emails", "Load your inbox first.")
            return
        email_options = {f"{m.subject} ({m.sender})": m for m in messages}
        selected = st.selectbox("Select email", list(email_options.keys()))
        if selected:
            msg = email_options[selected]
            action = st.selectbox("Action", [
                "Draft Reply", "Summarize", "Categorize", "Detect Scam",
            ])
            if st.button("Run AI Action", type="primary"):
                with st.spinner("Processing..."):
                    try:
                        with analytics_service.track(f"gmail_{action.lower().replace(' ', '_')}") as ctx:
                            if action == "Draft Reply":
                                result = email_service.reply(msg.body, "Respond appropriately", "Professional")
                            elif action == "Summarize":
                                result = email_service.summarize(msg.body, "short")
                            elif action == "Detect Scam":
                                from services.scam_detector_service import ScamDetectorService
                                scam = ScamDetectorService(email_service.llm).analyze(msg.body)
                                st.metric("Scam Probability", f"{scam.scam_probability}%")
                                st.warning(scam.verdict)
                                ctx["ai_score"] = 100 - scam.scam_probability
                                st.stop()
                            else:
                                result = email_service.summarize(
                                    f"Categorize: {msg.subject}\n{msg.body}", "short"
                                )
                            ctx["ai_score"] = 85.0
                        render_email_output(result.content)
                    except Exception as exc:
                        show_error(f"AI action failed: {exc}. Is Ollama running?")
