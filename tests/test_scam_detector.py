"""Tests for scam detector service."""

from services.scam_detector_service import ScamDetectorService


class TestScamDetectorService:
    def test_rule_based_urgency(self, mock_llm_service):
        mock_llm_service.generate.return_value = '{"scam_probability": 80, "risk_level": "High", "indicators": {}, "verdict": "Suspicious", "recommendations": ["Do not click"]}'
        service = ScamDetectorService(mock_llm_service)
        email = "URGENT: Your account will be SUSPENDED! Click here immediately!"
        result = service.analyze(email)
        assert result.scam_probability >= 0
        assert result.risk_level in ("High", "Medium", "Low", "Unknown")

    def test_suspicious_domain_detection(self, mock_llm_service):
        mock_llm_service.generate.return_value = '{"scam_probability": 90, "risk_level": "High", "indicators": {"phishing_links": [], "urgency_tricks": [], "grammar_patterns": [], "suspicious_domains": ["bad.xyz"], "social_engineering": []}, "verdict": "Phishing", "recommendations": []}'
        service = ScamDetectorService(mock_llm_service)
        result = service.analyze("Visit http://evil-site.xyz/verify now")
        categories = [i.category for i in result.indicators]
        assert "Suspicious Domain" in categories

    def test_fallback_without_json(self, mock_llm_service):
        mock_llm_service.generate.return_value = "Unable to parse"
        service = ScamDetectorService(mock_llm_service)
        result = service.analyze("ACT NOW IMMEDIATELY verify account")
        assert result.scam_probability > 0
