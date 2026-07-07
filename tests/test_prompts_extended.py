"""Extended prompt tests."""

from prompts.email_prompts import EmailPrompts


class TestEmailPromptsExtended:
    def test_summarize_prompt(self):
        prompt = EmailPrompts.summarize_email("Long email", "long")
        assert "Long email" in prompt

    def test_analyze_tone_prompt(self):
        prompt = EmailPrompts.analyze_tone("Email text")
        assert "Analyze the tone" in prompt

    def test_improve_prompt(self):
        prompt = EmailPrompts.improve_email("Original", "Formal")
        assert "Formal" in prompt

    def test_action_items_prompt(self):
        prompt = EmailPrompts.extract_action_items("Do this by Friday")
        assert "action items" in prompt.lower()

    def test_subject_lines_prompt(self):
        prompt = EmailPrompts.generate_subject_lines("Body", 3)
        assert "3" in prompt
