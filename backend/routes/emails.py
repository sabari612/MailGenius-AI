"""Email API routes."""

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from backend.routes.auth import get_current_user
from services.email_service import EmailService
from services.scam_detector_service import ScamDetectorService
from services.writing_coach_service import WritingCoachService

router = APIRouter()


class EmailRequest(BaseModel):
    content: str = Field(..., min_length=1)


class ComposeRequest(BaseModel):
    purpose: str
    recipient: str = ""
    tone: str = "Professional"
    key_points: str


@router.post("/analyze/coach")
def analyze_coach(request: EmailRequest, user: dict = Depends(get_current_user)) -> dict:
    """Run writing coach analysis."""
    coach = WritingCoachService()
    result = coach.analyze(request.content)
    return {
        "scores": [{"name": s.name, "score": s.score, "explanation": s.explanation} for s in result.scores],
        "overall_summary": result.overall_summary,
        "top_improvements": result.top_improvements,
    }


@router.post("/analyze/scam")
def analyze_scam(request: EmailRequest, user: dict = Depends(get_current_user)) -> dict:
    """Run scam detection analysis."""
    detector = ScamDetectorService()
    result = detector.analyze(request.content)
    return {
        "scam_probability": result.scam_probability,
        "risk_level": result.risk_level,
        "verdict": result.verdict,
        "recommendations": result.recommendations,
    }


@router.post("/compose")
def compose_email(request: ComposeRequest, user: dict = Depends(get_current_user)) -> dict:
    """Compose an email via API."""
    service = EmailService()
    result = service.compose(
        purpose=request.purpose,
        recipient=request.recipient,
        tone=request.tone,
        email_type="General",
        key_points=request.key_points,
    )
    return {"content": result.content, "operation": result.operation}
