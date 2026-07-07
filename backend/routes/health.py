"""Health check routes."""

from fastapi import APIRouter

router = APIRouter()


@router.get("/health")
def health_check() -> dict[str, str]:
    """Return API health status."""
    return {"status": "healthy", "service": "mailgenius-api", "version": "2.0.0"}


@router.get("/ready")
def readiness_check() -> dict[str, str]:
    """Return readiness status."""
    return {"status": "ready"}
