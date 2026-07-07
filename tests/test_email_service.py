"""Tests for email generation service."""

from services.email_service import EmailService


class TestEmailService:
    def test_compose(self, mock_llm_service):
        service = EmailService(mock_llm_service)
        result = service.compose(
            purpose="Follow up",
            recipient="Jane",
            tone="Professional",
            email_type="Follow-up",
            key_points="Check project status",
        )
        assert result.operation == "compose"
        assert "Subject:" in result.content
        mock_llm_service.generate.assert_called_once()

    def test_reply(self, mock_llm_service):
        service = EmailService(mock_llm_service)
        result = service.reply("Original email", "Accept meeting", "Friendly")
        assert result.operation == "reply"

    def test_summarize(self, mock_llm_service):
        service = EmailService(mock_llm_service)
        result = service.summarize("Long email content", "short")
        assert result.operation == "summarize"
        assert result.metadata["summary_length"] == "short"

    def test_parse_subject_and_body(self):
        content = "Subject: Test Subject\n\nEmail body here."
        subject, body = EmailService.parse_subject_and_body(content)
        assert subject == "Test Subject"
        assert "Email body" in body

    def test_parse_without_subject(self):
        content = "Just a body without subject line."
        subject, body = EmailService.parse_subject_and_body(content)
        assert subject == ""
        assert "Just a body" in body
