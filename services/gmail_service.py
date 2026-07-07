"""Gmail demo inbox service."""

import base64
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any, Optional

from database import GmailCacheRepository
from utils.config import get_config


@dataclass
class GmailMessage:
    """Structured Gmail message."""

    id: str
    thread_id: str
    subject: str
    sender: str
    body: str
    category: str = ""
    priority: str = ""
    is_read: bool = False
    received_at: str = ""


DEMO_INBOX: list[dict[str, Any]] = [
    {
        "id": "demo_001",
        "thread_id": "t001",
        "subject": "Invoice #INV-2026-0342 - Payment Due",
        "sender": "billing@acmecorp.com",
        "body": "Dear Customer,\n\nPlease find attached invoice #INV-2026-0342 for $4,500.00.\nPayment is due by March 15, 2026.\n\nThank you,\nAccounts Receivable",
        "category": "Invoices",
        "priority": "High",
        "is_read": False,
        "received_at": (datetime.now() - timedelta(days=2)).isoformat(),
    },
    {
        "id": "demo_002",
        "thread_id": "t002",
        "subject": "Team Meeting Tomorrow at 3 PM",
        "sender": "john.manager@company.com",
        "body": "Hi Team,\n\nMeeting tomorrow at 3 PM in Conference Room B.\n\nBring your Q1 reports. John will present the roadmap.\n\nThanks,\nJohn",
        "category": "Meetings",
        "priority": "High",
        "is_read": False,
        "received_at": (datetime.now() - timedelta(hours=5)).isoformat(),
    },
    {
        "id": "demo_003",
        "thread_id": "t003",
        "subject": "URGENT: Verify Your Account Immediately",
        "sender": "security-alert@suspicious-bank.xyz",
        "body": "Your account will be SUSPENDED within 24 hours!\n\nClick here immediately: http://192.168.1.1/verify\n\nConfirm your identity NOW or lose access.",
        "category": "Spam",
        "priority": "High",
        "is_read": False,
        "received_at": (datetime.now() - timedelta(hours=1)).isoformat(),
    },
    {
        "id": "demo_004",
        "thread_id": "t004",
        "subject": "Re: Project Proposal Feedback",
        "sender": "sarah.client@enterprise.io",
        "body": "Hi,\n\nThanks for the proposal. Could you revise the timeline section and resend by Friday?\n\nBest,\nSarah",
        "category": "Primary",
        "priority": "Medium",
        "is_read": True,
        "received_at": (datetime.now() - timedelta(days=1)).isoformat(),
    },
    {
        "id": "demo_005",
        "thread_id": "t005",
        "subject": "Invoice #INV-2026-0298 - February Services",
        "sender": "billing@vendorsupply.com",
        "body": "Invoice for February consulting services: $2,100.00\nDue date: February 28, 2026.",
        "category": "Invoices",
        "priority": "Medium",
        "is_read": True,
        "received_at": (datetime.now() - timedelta(days=25)).isoformat(),
    },
]


class GmailService:
    """Demo Gmail inbox with sample messages."""

    def __init__(self) -> None:
        self.config = get_config()
        self.cache = GmailCacheRepository()
        self._user_email: Optional[str] = None
        self._demo_mode = False
        self._demo_loaded = False

    @property
    def is_connected(self) -> bool:
        """Return True if demo inbox is loaded."""
        return self._demo_loaded

    @property
    def is_demo_mode(self) -> bool:
        return self._demo_loaded

    @property
    def user_email(self) -> str:
        return self._user_email or "demo@mailgenius.ai"

    def disconnect(self) -> None:
        """Clear loaded demo inbox state."""
        self._user_email = None
        self._demo_loaded = False
        self._demo_mode = False

    def enable_demo_mode(self) -> None:
        """Enable demo inbox with sample emails."""
        self._demo_mode = True
        self._demo_loaded = True
        for msg in DEMO_INBOX:
            self.cache.upsert(
                email_id=msg["id"],
                thread_id=msg["thread_id"],
                subject=msg["subject"],
                sender=msg["sender"],
                body=msg["body"],
                category=msg.get("category", ""),
                priority=msg.get("priority", ""),
                is_read=msg.get("is_read", False),
                received_at=msg.get("received_at", ""),
            )

    def fetch_inbox(self, max_results: int = 20) -> list[GmailMessage]:
        """Fetch inbox messages from demo cache."""
        cached = self.cache.get_all(limit=max_results)
        if not cached:
            self.enable_demo_mode()
            cached = self.cache.get_all(limit=max_results)
        return [self._dict_to_message(m) for m in cached]

    @staticmethod
    def _dict_to_message(data: dict[str, Any]) -> GmailMessage:
        return GmailMessage(
            id=data["id"],
            thread_id=data.get("thread_id", ""),
            subject=data.get("subject", ""),
            sender=data.get("sender", ""),
            body=data.get("body", ""),
            category=data.get("category", ""),
            priority=data.get("priority", ""),
            is_read=bool(data.get("is_read", False)),
            received_at=data.get("received_at", ""),
        )

    def get_unread(self, limit: int = 20) -> list[GmailMessage]:
        """Get unread messages."""
        cached = self.cache.get_unread(limit=limit)
        return [self._dict_to_message(m) for m in cached]

    def search(self, query: str, limit: int = 20) -> list[GmailMessage]:
        """Search emails by text query."""
        results = self.cache.search_by_text(query, limit=limit)
        return [self._dict_to_message(m) for m in results]

    def search_invoices_last_month(self) -> list[GmailMessage]:
        """Example natural search: invoices from last month."""
        all_msgs = [self._dict_to_message(m) for m in self.cache.get_all(limit=100)]
        return [
            m for m in all_msgs
            if "invoice" in m.subject.lower() or "invoice" in m.body.lower()
        ]
