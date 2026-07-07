"""Tests for prompt templates."""

from prompts.advanced_prompts import AdvancedPrompts
from prompts.email_prompts import EmailPrompts


class TestEmailPrompts:
    def test_compose_includes_fields(self):
        prompt = EmailPrompts.compose_email(
            purpose="Meeting",
            recipient="John",
            tone="Professional",
            email_type="Meeting Request",
            key_points="Schedule for Tuesday",
        )
        assert "Meeting" in prompt
        assert "John" in prompt
        assert "Professional" in prompt

    def test_smart_reply_includes_email(self):
        prompt = EmailPrompts.smart_reply(
            original_email="Hello there",
            reply_intent="Accept",
            tone="Friendly",
        )
        assert "Hello there" in prompt
        assert "Accept" in prompt

    def test_parse_subject_and_body(self):
        content = "Subject: Hello World\n\nDear Team,\n\nThanks."
        from services.email_service import EmailService
        subject, body = EmailService.parse_subject_and_body(content)
        assert subject == "Hello World"
        assert "Dear Team" in body


class TestAdvancedPrompts:
    def test_rewrite_style(self):
        prompt = AdvancedPrompts.rewrite("more_professional", "Hello")
        assert "professional" in prompt.lower()
        assert "Hello" in prompt

    def test_system_prompt_exists(self):
        assert len(AdvancedPrompts.AGENT_SYSTEM) > 20
