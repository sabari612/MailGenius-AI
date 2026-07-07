"""Streamlit view modules for MailGenius AI."""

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

__all__ = [
    "render_assistant_page",
    "render_attachments_page",
    "render_dashboard_page",
    "render_gmail_page",
    "render_history_page",
    "render_meeting_page",
    "render_reports_page",
    "render_scam_detector_page",
    "render_settings_page",
    "render_studio_page",
    "render_summarize_page",
    "render_writing_coach_page",
]
