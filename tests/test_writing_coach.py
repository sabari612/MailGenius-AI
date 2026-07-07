"""Tests for writing coach service."""


from services.writing_coach_service import WritingCoachService


class TestWritingCoachService:
    def test_analyze_with_json(self, mock_llm_service, mock_llm_json_scores):
        mock_llm_service.generate.return_value = mock_llm_json_scores
        service = WritingCoachService(mock_llm_service)
        result = service.analyze("Dear team, please review the attached report.")
        assert len(result.scores) == 5
        assert result.scores[0].score > 0
        assert result.overall_summary == "Strong email overall."

    def test_average_score(self, mock_llm_service, mock_llm_json_scores):
        mock_llm_service.generate.return_value = mock_llm_json_scores
        service = WritingCoachService(mock_llm_service)
        result = service.analyze("Test email body content here.")
        avg = service.average_score(result)
        assert 80 <= avg <= 100

    def test_fallback_without_json(self, mock_llm_service):
        mock_llm_service.generate.return_value = "Plain text analysis"
        service = WritingCoachService(mock_llm_service)
        result = service.analyze("Email content")
        assert len(result.scores) >= 1
