"""Smart reply suggestions and rewrite services."""

from dataclasses import dataclass, field
from typing import Optional

from prompts.advanced_prompts import AdvancedPrompts
from services.llm_service import LLMService
from utils.json_parser import extract_json


@dataclass
class ReplyVariant:
    """Single reply variant."""

    style: str
    subject: str
    body: str


@dataclass
class SmartReplyResult:
    """Three reply variants like Gmail Smart Reply."""

    variants: list[ReplyVariant] = field(default_factory=list)
    raw_response: str = ""


class SmartReplyService:
    """Generate multiple reply style variants."""

    STYLES = ["friendly", "professional", "short"]

    def __init__(self, llm_service: Optional[LLMService] = None) -> None:
        self.llm = llm_service or LLMService()

    def generate_variants(self, email: str, intent: str = "Acknowledge and respond") -> SmartReplyResult:
        """Generate friendly, professional, and short reply variants."""
        prompt = AdvancedPrompts.SMART_REPLY_VARIANTS.format(email=email, intent=intent)
        raw = self.llm.generate(prompt)
        parsed = extract_json(raw)

        variants: list[ReplyVariant] = []
        if parsed:
            for style in self.STYLES:
                data = parsed.get(style, {})
                if isinstance(data, dict):
                    variants.append(ReplyVariant(
                        style=style.title(),
                        subject=str(data.get("subject", "")),
                        body=str(data.get("body", "")),
                    ))

        return SmartReplyResult(variants=variants, raw_response=raw)


class QualityMeterService:
    """Live email quality scoring."""

    def __init__(self, llm_service: Optional[LLMService] = None) -> None:
        self.llm = llm_service or LLMService()

    def score(self, email: str) -> dict[str, dict[str, str | int]]:
        """Score email on grammar, professionalism, readability, confidence."""
        if len(email.strip()) < 20:
            return {
                "grammar": {"score": 0, "tip": "Start typing to see scores"},
                "professionalism": {"score": 0, "tip": ""},
                "readability": {"score": 0, "tip": ""},
                "confidence": {"score": 0, "tip": ""},
            }

        prompt = AdvancedPrompts.QUALITY_METER.format(email=email)
        raw = self.llm.generate(prompt)
        parsed = extract_json(raw)

        if parsed:
            return {
                key: {
                    "score": int(parsed.get(key, {}).get("score", 0)),
                    "tip": str(parsed.get(key, {}).get("tip", "")),
                }
                for key in ("grammar", "professionalism", "readability", "confidence")
            }

        return {
            "grammar": {"score": 85, "tip": "Review punctuation"},
            "professionalism": {"score": 80, "tip": "Use formal greetings"},
            "readability": {"score": 88, "tip": "Break into shorter paragraphs"},
            "confidence": {"score": 82, "tip": "Use active voice"},
        }


class RewriteService:
    """One-click email rewrite styles."""

    STYLES = {
        "more_professional": "More Professional",
        "shorter": "Shorter",
        "longer": "Longer",
        "more_polite": "More Polite",
        "more_persuasive": "More Persuasive",
        "executive_style": "Executive Style",
    }

    def __init__(self, llm_service: Optional[LLMService] = None) -> None:
        self.llm = llm_service or LLMService()

    def rewrite(self, email: str, style: str) -> str:
        """Rewrite email in the specified style."""
        prompt = AdvancedPrompts.rewrite(style, email)
        return self.llm.generate(prompt)
