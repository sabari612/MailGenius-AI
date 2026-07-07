"""Analytics tracking service."""

import time
from contextlib import contextmanager
from typing import Any, Generator

from database import AnalyticsRepository


class AnalyticsService:
    """Track operations for dashboard metrics."""

    def __init__(self) -> None:
        self.repo = AnalyticsRepository()

    @contextmanager
    def track(
        self,
        operation: str,
        tone: str = "",
    ) -> Generator[dict[str, Any], None, None]:
        """Context manager to track operation timing and scores."""
        ctx: dict[str, Any] = {"ai_score": 0.0, "exported": False}
        start = time.perf_counter()
        try:
            yield ctx
        finally:
            elapsed_ms = int((time.perf_counter() - start) * 1000)
            self.repo.record(
                operation=operation,
                tone=tone,
                ai_score=ctx.get("ai_score", 0.0),
                response_time_ms=elapsed_ms,
                exported=ctx.get("exported", False),
            )

    def record_export(self, operation: str = "export") -> None:
        """Record an export event."""
        self.repo.record(operation=operation, exported=True)

    def get_dashboard_metrics(self) -> dict[str, Any]:
        """Return aggregated dashboard metrics."""
        return self.repo.get_dashboard_metrics()

    def mark_exported(self, ctx: dict[str, Any]) -> None:
        """Mark tracking context as exported."""
        ctx["exported"] = True
