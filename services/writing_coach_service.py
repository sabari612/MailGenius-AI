"""AI Writing Coach service with detailed scoring."""

from dataclasses import dataclass, field
from typing import Optional

from prompts.advanced_prompts import AdvancedPrompts
from services.llm_service import LLMService
from utils.json_parser import extract_json


@dataclass
class CoachScore:
    """Individual dimension score with explanation."""

    name: str
    score: int
    explanation: str


@dataclass
class WritingCoachResult:
    """Full writing coach analysis result."""

    scores: list[CoachScore] = field(default_factory=list)
    overall_summary: str = ""
    top_improvements: list[str] = field(default_factory=list)
    raw_analysis: str = ""


class WritingCoachService:
    """Provide detailed writing quality analysis."""

    SCORE_DIMENSIONS = [
        "professionalism", "clarity", "grammar", "confidence", "politeness",
    ]

    def __init__(self, llm_service: Optional[LLMService] = None) -> None:
        self.llm = llm_service or LLMService()

    def analyze(self, email: str) -> WritingCoachResult:
        """Analyze email and return structured coaching scores."""
        prompt = AdvancedPrompts.WRITING_COACH.format(email=email)
        raw = self.llm.generate(prompt)
        parsed = extract_json(raw)

        if parsed and "scores" in parsed:
            scores = []
            for dim in self.SCORE_DIMENSIONS:
                dim_data = parsed["scores"].get(dim, {})
                if isinstance(dim_data, dict):
                    scores.append(CoachScore(
                        name=dim.title(),
                        score=int(dim_data.get("score", 0)),
                        explanation=str(dim_data.get("explanation", "")),
                    ))
            return WritingCoachResult(
                scores=scores,
                overall_summary=str(parsed.get("overall_summary", "")),
                top_improvements=list(parsed.get("top_improvements", [])),
                raw_analysis=raw,
            )

        return WritingCoachResult(
            scores=[CoachScore("Overall", 75, "Analysis completed")],
            overall_summary=raw,
            raw_analysis=raw,
        )

    def average_score(self, result: WritingCoachResult) -> float:
        """Calculate average score across dimensions."""
        if not result.scores:
            return 0.0
        return sum(s.score for s in result.scores) / len(result.scores)
