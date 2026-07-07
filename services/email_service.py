"""Email processing service."""

from dataclasses import dataclass
from typing import Optional

from prompts.email_prompts import EmailPrompts
from services.llm_service import LLMService


@dataclass
class EmailResult:
    """Structured result from email operations."""

    content: str
    operation: str
    metadata: dict[str, str]


class EmailService:
    """Service for AI-powered email operations."""

    def __init__(self, llm_service: Optional[LLMService] = None) -> None:
        self.llm = llm_service or LLMService()

    def compose(
        self,
        purpose: str,
        recipient: str,
        tone: str,
        email_type: str,
        key_points: str,
        additional_context: str = "",
    ) -> EmailResult:
        """Compose a new email."""
        prompt = EmailPrompts.compose_email(
            purpose=purpose,
            recipient=recipient,
            tone=tone,
            email_type=email_type,
            key_points=key_points,
            additional_context=additional_context,
        )
        content = self.llm.generate(prompt)
        return EmailResult(
            content=content,
            operation="compose",
            metadata={
                "purpose": purpose,
                "recipient": recipient,
                "tone": tone,
                "email_type": email_type,
            },
        )

    def reply(
        self,
        original_email: str,
        reply_intent: str,
        tone: str,
        sender_name: str = "",
    ) -> EmailResult:
        """Generate a smart reply."""
        prompt = EmailPrompts.smart_reply(
            original_email=original_email,
            reply_intent=reply_intent,
            tone=tone,
            sender_name=sender_name,
        )
        content = self.llm.generate(prompt)
        return EmailResult(
            content=content,
            operation="reply",
            metadata={"tone": tone, "reply_intent": reply_intent},
        )

    def summarize(self, email_content: str, summary_length: str = "medium") -> EmailResult:
        """Summarize an email."""
        prompt = EmailPrompts.summarize_email(email_content, summary_length)
        content = self.llm.generate(prompt)
        return EmailResult(
            content=content,
            operation="summarize",
            metadata={"summary_length": summary_length},
        )

    def analyze_tone(self, email_content: str) -> EmailResult:
        """Analyze email tone and sentiment."""
        prompt = EmailPrompts.analyze_tone(email_content)
        content = self.llm.generate(prompt)
        return EmailResult(content=content, operation="analyze", metadata={})

    def improve(self, email_content: str, target_tone: str) -> EmailResult:
        """Improve an email with target tone."""
        prompt = EmailPrompts.improve_email(email_content, target_tone)
        content = self.llm.generate(prompt)
        return EmailResult(
            content=content,
            operation="improve",
            metadata={"target_tone": target_tone},
        )

    def extract_action_items(self, email_content: str) -> EmailResult:
        """Extract action items from email."""
        prompt = EmailPrompts.extract_action_items(email_content)
        content = self.llm.generate(prompt)
        return EmailResult(content=content, operation="action_items", metadata={})

    def generate_subject_lines(self, email_body: str, count: int = 5) -> EmailResult:
        """Generate subject line suggestions."""
        prompt = EmailPrompts.generate_subject_lines(email_body, count)
        content = self.llm.generate(prompt)
        return EmailResult(
            content=content,
            operation="subject_lines",
            metadata={"count": str(count)},
        )

    @staticmethod
    def parse_subject_and_body(content: str) -> tuple[str, str]:
        """Parse subject line and body from generated email content."""
        lines = content.strip().split("\n")
        subject = ""
        body_lines: list[str] = []
        body_started = False

        for line in lines:
            if line.lower().startswith("subject:") and not subject:
                subject = line.split(":", 1)[1].strip()
            elif subject and not body_started and not line.strip():
                body_started = True
            elif body_started or (subject and line.strip()):
                body_started = True
                body_lines.append(line)

        if not subject and lines:
            body_lines = lines

        return subject, "\n".join(body_lines).strip()
