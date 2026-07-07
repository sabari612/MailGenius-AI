"""Tests for meeting extractor service."""

import json

from services.meeting_extractor_service import MeetingExtractorService


class TestMeetingExtractorService:
    def test_extract_meeting_json(self, mock_llm_service):
        mock_llm_service.generate.return_value = json.dumps({
            "date": "2026-04-08",
            "time": "15:00",
            "timezone": "UTC",
            "location": "Conference Room B",
            "participants": ["John", "Team"],
            "action_items": [{"task": "Bring reports", "assignee": "Team", "deadline": ""}],
            "deadlines": ["2026-04-08"],
            "summary": "Team meeting tomorrow",
        })
        service = MeetingExtractorService(mock_llm_service)
        result = service.extract("Meeting tomorrow at 3 PM. Bring reports.")
        assert result.date == "2026-04-08"
        assert result.time == "15:00"
        assert "John" in result.participants
        assert len(result.action_items) == 1

    def test_extract_fallback(self, mock_llm_service):
        mock_llm_service.generate.return_value = "Plain text meeting info"
        service = MeetingExtractorService(mock_llm_service)
        result = service.extract("Quick sync at noon")
        assert result.summary == "Plain text meeting info"
