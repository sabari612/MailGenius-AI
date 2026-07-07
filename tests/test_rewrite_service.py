"""Tests for rewrite and smart reply services."""

import json

from services.rewrite_service import QualityMeterService, RewriteService, SmartReplyService


class TestRewriteService:
    def test_rewrite(self, mock_llm_service):
        service = RewriteService(mock_llm_service)
        result = service.rewrite("Hello team", "shorter")
        assert result == mock_llm_service.generate.return_value

    def test_all_styles_defined(self):
        assert len(RewriteService.STYLES) == 6


class TestSmartReplyService:
    def test_generate_variants(self, mock_llm_service):
        mock_llm_service.generate.return_value = json.dumps({
            "friendly": {"subject": "Re: Hi", "body": "Thanks!"},
            "professional": {"subject": "Re: Hi", "body": "Thank you for your email."},
            "short": {"subject": "Re: Hi", "body": "Thanks."},
        })
        service = SmartReplyService(mock_llm_service)
        result = service.generate_variants("Original email", "Acknowledge")
        assert len(result.variants) == 3
        assert result.variants[0].style == "Friendly"


class TestQualityMeterService:
    def test_short_text_returns_zero_scores(self, mock_llm_service):
        service = QualityMeterService(mock_llm_service)
        scores = service.score("Hi")
        assert scores["grammar"]["score"] == 0

    def test_score_with_json(self, mock_llm_service):
        mock_llm_service.generate.return_value = json.dumps({
            "grammar": {"score": 98, "tip": "Good"},
            "professionalism": {"score": 89, "tip": "Formal"},
            "readability": {"score": 95, "tip": "Clear"},
            "confidence": {"score": 90, "tip": "Strong"},
        })
        service = QualityMeterService(mock_llm_service)
        scores = service.score("Dear team, this is a sufficiently long email draft for scoring.")
        assert scores["grammar"]["score"] == 98
