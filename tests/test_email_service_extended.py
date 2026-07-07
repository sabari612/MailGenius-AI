"""Extended tests for email service."""

from services.email_service import EmailService


class TestEmailServiceExtended:
    def test_analyze_tone(self, mock_llm_service):
        service = EmailService(mock_llm_service)
        result = service.analyze_tone("Dear team, please review.")
        assert result.operation == "analyze"

    def test_improve(self, mock_llm_service):
        service = EmailService(mock_llm_service)
        result = service.improve("Hey, whats up?", "Professional")
        assert result.operation == "improve"
        assert result.metadata["target_tone"] == "Professional"

    def test_extract_action_items(self, mock_llm_service):
        service = EmailService(mock_llm_service)
        result = service.extract_action_items("Please send the report by Friday.")
        assert result.operation == "action_items"

    def test_generate_subject_lines(self, mock_llm_service):
        service = EmailService(mock_llm_service)
        result = service.generate_subject_lines("Email body content here.", count=3)
        assert result.operation == "subject_lines"
        assert result.metadata["count"] == "3"
