"""Application-wide constants."""

from typing import Final

APP_NAME: Final[str] = "MailGenius AI"
APP_VERSION: Final[str] = "2.0.0"

PAGE_NAMES: Final[dict[str, str]] = {
    "dashboard": "Dashboard",
    "assistant": "AI Assistant",
    "gmail": "Gmail Inbox",
    "studio": "Email Studio",
    "writing_coach": "Writing Coach",
    "scam_detector": "Scam Detector",
    "meeting": "Meeting Extractor",
    "attachments": "Attachments",
    "summarize": "Summarize",
    "history": "History",
    "reports": "Reports",
    "settings": "Settings",
}

PAGE_SECTIONS: Final[dict[str, list[str]]] = {
    "Intelligence": ["dashboard", "assistant"],
    "Email Tools": ["gmail", "studio", "summarize"],
    "Analysis": ["writing_coach", "scam_detector", "meeting", "attachments"],
    "Manage": ["history", "reports", "settings"],
}

EMAIL_TONES: Final[list[str]] = [
    "Professional",
    "Friendly",
    "Formal",
    "Casual",
    "Persuasive",
    "Empathetic",
    "Concise",
]

EMAIL_TYPES: Final[list[str]] = [
    "Business Proposal",
    "Follow-up",
    "Meeting Request",
    "Thank You",
    "Apology",
    "Introduction",
    "Job Application",
    "Customer Support",
    "Newsletter",
    "General",
]

LLM_PROVIDERS: Final[list[str]] = ["ollama", "huggingface"]

COLOR_PALETTE: Final[dict[str, str]] = {
    "primary": "#2563EB",
    "primary_dark": "#1D4ED8",
    "secondary": "#64748B",
    "success": "#059669",
    "warning": "#D97706",
    "danger": "#DC2626",
    "background": "#F8FAFC",
    "surface": "#FFFFFF",
    "text": "#0F172A",
    "text_muted": "#64748B",
    "border": "#E2E8F0",
}
