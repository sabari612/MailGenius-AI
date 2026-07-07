"""Meeting information extraction service."""

from dataclasses import dataclass, field
from typing import Optional

from prompts.advanced_prompts import AdvancedPrompts
from services.llm_service import LLMService
from utils.json_parser import extract_json


@dataclass
class ActionItem:
    """Extracted action item."""

    task: str
    assignee: str = ""
    deadline: str = ""


@dataclass
class MeetingExtractionResult:
    """Structured meeting extraction output."""

    date: str = ""
    time: str = ""
    timezone: str = ""
    location: str = ""
    participants: list[str] = field(default_factory=list)
    action_items: list[ActionItem] = field(default_factory=list)
    deadlines: list[str] = field(default_factory=list)
    summary: str = ""
    raw_analysis: str = ""


class MeetingExtractorService:
    """Extract meeting details from email content."""

    def __init__(self, llm_service: Optional[LLMService] = None) -> None:
        self.llm = llm_service or LLMService()

    def extract(self, email: str) -> MeetingExtractionResult:
        """Extract meeting information from email."""
        prompt = AdvancedPrompts.MEETING_EXTRACTOR.format(email=email)
        raw = self.llm.generate(prompt)
        parsed = extract_json(raw)

        if parsed:
            action_items = [
                ActionItem(
                    task=str(item.get("task", "")),
                    assignee=str(item.get("assignee", "")),
                    deadline=str(item.get("deadline", "")),
                )
                for item in parsed.get("action_items", [])
                if isinstance(item, dict)
            ]
            return MeetingExtractionResult(
                date=str(parsed.get("date", "")),
                time=str(parsed.get("time", "")),
                timezone=str(parsed.get("timezone", "")),
                location=str(parsed.get("location", "")),
                participants=list(parsed.get("participants", [])),
                action_items=action_items,
                deadlines=list(parsed.get("deadlines", [])),
                summary=str(parsed.get("summary", "")),
                raw_analysis=raw,
            )

        return MeetingExtractionResult(summary=raw, raw_analysis=raw)
