"""Fake email and scam detection service."""

import re
from dataclasses import dataclass, field
from typing import Optional
from urllib.parse import urlparse

from prompts.advanced_prompts import AdvancedPrompts
from services.llm_service import LLMService
from utils.json_parser import extract_json


URGENCY_PATTERNS = [
    r"urgent(ly)?", r"immediately", r"act now", r"within \d+ hours",
    r"account (will be )?suspended", r"verify (your )?account", r"click here",
    r"limited time", r"final notice", r"wire transfer", r"confirm your identity",
]

SUSPICIOUS_TLD = {".xyz", ".top", ".click", ".buzz", ".gq", ".ml", ".tk", ".cf"}


@dataclass
class ScamIndicator:
    """Single scam indicator finding."""

    category: str
    detail: str
    severity: str


@dataclass
class ScamDetectionResult:
    """Full scam detection analysis."""

    scam_probability: int
    risk_level: str
    indicators: list[ScamIndicator] = field(default_factory=list)
    verdict: str = ""
    recommendations: list[str] = field(default_factory=list)
    phishing_links: list[dict[str, str]] = field(default_factory=list)
    raw_analysis: str = ""


class ScamDetectorService:
    """Detect fake emails, phishing, and social engineering."""

    def __init__(self, llm_service: Optional[LLMService] = None) -> None:
        self.llm = llm_service or LLMService()

    def _rule_based_scan(self, email: str) -> list[ScamIndicator]:
        """Run heuristic rule-based checks."""
        indicators: list[ScamIndicator] = []
        lower = email.lower()

        for pattern in URGENCY_PATTERNS:
            if re.search(pattern, lower):
                indicators.append(ScamIndicator(
                    category="Urgency Trick",
                    detail=f"Matched pattern: {pattern}",
                    severity="Medium",
                ))
                break

        urls = re.findall(r"https?://[^\s<>\"']+", email)
        for url in urls:
            parsed = urlparse(url)
            domain = parsed.netloc.lower()
            for tld in SUSPICIOUS_TLD:
                if domain.endswith(tld):
                    indicators.append(ScamIndicator(
                        category="Suspicious Domain",
                        detail=f"Suspicious TLD in: {domain}",
                        severity="High",
                    ))
            if re.search(r"\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}", domain):
                indicators.append(ScamIndicator(
                    category="Suspicious Domain",
                    detail=f"IP-based URL: {url}",
                    severity="High",
                ))

        if re.search(r"[A-Z]{5,}", email):
            caps_words = len(re.findall(r"\b[A-Z]{4,}\b", email))
            if caps_words >= 3:
                indicators.append(ScamIndicator(
                    category="Grammar Pattern",
                    detail="Excessive ALL CAPS words detected",
                    severity="Low",
                ))

        return indicators

    def analyze(self, email: str) -> ScamDetectionResult:
        """Perform full scam analysis combining rules and AI."""
        rule_indicators = self._rule_based_scan(email)
        prompt = AdvancedPrompts.SCAM_DETECTOR.format(email=email)
        raw = self.llm.generate(prompt)
        parsed = extract_json(raw)

        if parsed:
            indicators = list(rule_indicators)
            ai_indicators = parsed.get("indicators", {})
            for trick in ai_indicators.get("urgency_tricks", []):
                indicators.append(ScamIndicator("Urgency Trick", str(trick), "Medium"))
            for domain in ai_indicators.get("suspicious_domains", []):
                indicators.append(ScamIndicator("Suspicious Domain", str(domain), "High"))
            for pattern in ai_indicators.get("grammar_patterns", []):
                indicators.append(ScamIndicator("Grammar Pattern", str(pattern), "Low"))
            for tactic in ai_indicators.get("social_engineering", []):
                indicators.append(ScamIndicator("Social Engineering", str(tactic), "High"))

            return ScamDetectionResult(
                scam_probability=int(parsed.get("scam_probability", 0)),
                risk_level=str(parsed.get("risk_level", "Unknown")),
                indicators=indicators,
                verdict=str(parsed.get("verdict", "")),
                recommendations=list(parsed.get("recommendations", [])),
                phishing_links=list(ai_indicators.get("phishing_links", [])),
                raw_analysis=raw,
            )

        rule_score = min(len(rule_indicators) * 20, 80)
        return ScamDetectionResult(
            scam_probability=rule_score,
            risk_level="High" if rule_score > 60 else "Medium" if rule_score > 30 else "Low",
            indicators=rule_indicators,
            verdict="Rule-based analysis completed.",
            recommendations=["Verify sender identity", "Do not click suspicious links"],
            raw_analysis=raw,
        )
