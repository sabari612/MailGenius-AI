"""
MailGenius AI - Production AI Email Assistant v2

Main application entry point with sidebar navigation and modular page routing.
"""

import sys
from pathlib import Path

# Ensure project root is on sys.path for reliable imports
_PROJECT_ROOT = Path(__file__).resolve().parent
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

import streamlit as st

from components.sidebar import render_sidebar
from components.ui_styles import apply_custom_styles
from views.assistant import render_assistant_page
from views.attachments import render_attachments_page
from views.dashboard import render_dashboard_page
from views.email_studio import render_studio_page
from views.gmail_inbox import render_gmail_page
from views.history_page import render_history_page
from views.meeting_extractor import render_meeting_page
from views.reports_page import render_reports_page
from views.scam_detector import render_scam_detector_page
from views.settings import render_settings_page
from views.summarize import render_summarize_page
from views.writing_coach import render_writing_coach_page
from services.agent_service import AgentService
from services.analytics_service import AnalyticsService
from services.attachment_service import AttachmentService
from services.email_service import EmailService
from services.gmail_service import GmailService
from services.history_service import HistoryService
from services.llm_service import LLMService
from services.meeting_extractor_service import MeetingExtractorService
from services.report_service import ReportService
from services.scam_detector_service import ScamDetectorService
from services.vector_store_service import VectorStoreService
from services.writing_coach_service import WritingCoachService
from utils.config import get_config


def initialize_session_state() -> None:
    """Initialize Streamlit session state with service instances."""
    config = get_config()

    if "llm_service" not in st.session_state:
        st.session_state.llm_service = LLMService(config)

    if "email_service" not in st.session_state:
        st.session_state.email_service = EmailService(st.session_state.llm_service)

    if "history_service" not in st.session_state:
        st.session_state.history_service = HistoryService(config)

    if "report_service" not in st.session_state:
        st.session_state.report_service = ReportService(config)

    if "analytics_service" not in st.session_state:
        st.session_state.analytics_service = AnalyticsService()

    if "agent_service" not in st.session_state:
        st.session_state.agent_service = AgentService(st.session_state.llm_service)

    if "gmail_service" not in st.session_state:
        st.session_state.gmail_service = GmailService()

    if "vector_store" not in st.session_state:
        st.session_state.vector_store = VectorStoreService()

    if "writing_coach" not in st.session_state:
        st.session_state.writing_coach = WritingCoachService(st.session_state.llm_service)

    if "scam_detector" not in st.session_state:
        st.session_state.scam_detector = ScamDetectorService(st.session_state.llm_service)

    if "meeting_extractor" not in st.session_state:
        st.session_state.meeting_extractor = MeetingExtractorService(st.session_state.llm_service)

    if "attachment_service" not in st.session_state:
        st.session_state.attachment_service = AttachmentService(st.session_state.llm_service)

    if "model_info" not in st.session_state:
        st.session_state.model_info = st.session_state.llm_service.get_model_info()

    if "gmail_loaded" not in st.session_state:
        st.session_state.gmail_loaded = False


def route_page(page: str) -> None:
    """Route to the selected page module."""
    llm_service: LLMService = st.session_state.llm_service
    email_service: EmailService = st.session_state.email_service
    history_service: HistoryService = st.session_state.history_service
    report_service: ReportService = st.session_state.report_service
    analytics_service: AnalyticsService = st.session_state.analytics_service
    agent_service: AgentService = st.session_state.agent_service
    gmail_service: GmailService = st.session_state.gmail_service
    vector_store: VectorStoreService = st.session_state.vector_store
    writing_coach: WritingCoachService = st.session_state.writing_coach
    scam_detector: ScamDetectorService = st.session_state.scam_detector
    meeting_extractor: MeetingExtractorService = st.session_state.meeting_extractor
    attachment_service: AttachmentService = st.session_state.attachment_service

    page_handlers = {
        "dashboard": lambda: render_dashboard_page(history_service, analytics_service),
        "assistant": lambda: render_assistant_page(agent_service, analytics_service),
        "gmail": lambda: render_gmail_page(
            gmail_service, email_service, vector_store, analytics_service,
        ),
        "studio": lambda: render_studio_page(
            email_service, history_service, report_service, analytics_service,
        ),
        "writing_coach": lambda: render_writing_coach_page(
            writing_coach, history_service, analytics_service,
        ),
        "scam_detector": lambda: render_scam_detector_page(
            scam_detector, history_service, analytics_service,
        ),
        "meeting": lambda: render_meeting_page(
            meeting_extractor, history_service, analytics_service,
        ),
        "attachments": lambda: render_attachments_page(
            attachment_service, history_service, analytics_service,
        ),
        "summarize": lambda: render_summarize_page(
            email_service, history_service, report_service,
        ),
        "history": lambda: render_history_page(history_service),
        "reports": lambda: render_reports_page(report_service),
        "settings": lambda: render_settings_page(llm_service),
    }

    handler = page_handlers.get(page)
    if handler:
        handler()
    else:
        st.error(f"Unknown page: {page}")


def main() -> None:
    """Application main entry point."""
    config = get_config()

    st.set_page_config(
        page_title=config.app_title,
        page_icon="assets/icon.png" if (config.assets_dir / "icon.png").exists() else None,
        layout="wide",
        initial_sidebar_state="expanded",
    )

    apply_custom_styles()
    initialize_session_state()
    selected_page = render_sidebar()
    route_page(selected_page)


if __name__ == "__main__":
    main()
