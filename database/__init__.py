"""SQLite database layer for MailGenius AI."""

import sqlite3
import threading
from contextlib import contextmanager
from datetime import datetime
from typing import Any, Generator

from utils.config import BASE_DIR

DB_PATH = BASE_DIR / "data" / "mailgenius.db"
_schema_lock = threading.Lock()
_schema_initialized = False


def init_db() -> None:
    """Initialize database schema."""
    global _schema_initialized
    with _schema_lock:
        if _schema_initialized:
            return
        DB_PATH.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(DB_PATH))
        try:
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS analytics (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    operation TEXT NOT NULL,
                    tone TEXT,
                    ai_score REAL,
                    response_time_ms INTEGER,
                    exported INTEGER DEFAULT 0,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS gmail_cache (
                    id TEXT PRIMARY KEY,
                    thread_id TEXT,
                    subject TEXT,
                    sender TEXT,
                    body TEXT,
                    category TEXT,
                    priority TEXT,
                    is_read INTEGER DEFAULT 0,
                    received_at TEXT,
                    cached_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS user_sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    email TEXT UNIQUE,
                    access_token TEXT,
                    refresh_token TEXT,
                    token_expiry TEXT,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS chat_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
            """)
            conn.commit()
            _schema_initialized = True
        finally:
            conn.close()


@contextmanager
def get_connection() -> Generator[sqlite3.Connection, None, None]:
    """Context manager for database connections."""
    init_db()
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


class AnalyticsRepository:
    """Persist and query analytics data."""

    @staticmethod
    def record(
        operation: str,
        tone: str = "",
        ai_score: float = 0.0,
        response_time_ms: int = 0,
        exported: bool = False,
    ) -> None:
        with get_connection() as conn:
            conn.execute(
                """INSERT INTO analytics
                   (operation, tone, ai_score, response_time_ms, exported, created_at)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (operation, tone, ai_score, response_time_ms, int(exported), datetime.now().isoformat()),
            )

    @staticmethod
    def get_dashboard_metrics() -> dict[str, Any]:
        with get_connection() as conn:
            today = datetime.now().strftime("%Y-%m-%d")
            today_count = conn.execute(
                "SELECT COUNT(*) FROM analytics WHERE created_at LIKE ?",
                (f"{today}%",),
            ).fetchone()[0]

            avg_score = conn.execute(
                "SELECT AVG(ai_score) FROM analytics WHERE ai_score > 0"
            ).fetchone()[0] or 0

            top_tone_row = conn.execute(
                """SELECT tone, COUNT(*) as cnt FROM analytics
                   WHERE tone != '' GROUP BY tone ORDER BY cnt DESC LIMIT 1"""
            ).fetchone()
            top_tone = top_tone_row["tone"] if top_tone_row else "N/A"

            avg_response = conn.execute(
                "SELECT AVG(response_time_ms) FROM analytics WHERE response_time_ms > 0"
            ).fetchone()[0] or 0

            export_count = conn.execute(
                "SELECT COUNT(*) FROM analytics WHERE exported = 1"
            ).fetchone()[0]

            weekly = conn.execute(
                """SELECT DATE(created_at) as day, COUNT(*) as cnt
                   FROM analytics
                   WHERE created_at >= DATE('now', '-7 days')
                   GROUP BY DATE(created_at) ORDER BY day"""
            ).fetchall()

            operation_breakdown = conn.execute(
                """SELECT operation, COUNT(*) as cnt FROM analytics
                   GROUP BY operation ORDER BY cnt DESC"""
            ).fetchall()

        return {
            "emails_today": today_count,
            "avg_ai_score": round(avg_score, 1),
            "most_used_tone": top_tone,
            "avg_response_time_ms": round(avg_response, 0),
            "export_count": export_count,
            "weekly_activity": [{"day": r["day"], "count": r["cnt"]} for r in weekly],
            "operation_breakdown": {r["operation"]: r["cnt"] for r in operation_breakdown},
        }


class GmailCacheRepository:
    """Cache Gmail messages locally."""

    @staticmethod
    def upsert(
        email_id: str,
        thread_id: str,
        subject: str,
        sender: str,
        body: str,
        category: str = "",
        priority: str = "",
        is_read: bool = False,
        received_at: str = "",
    ) -> None:
        with get_connection() as conn:
            conn.execute(
                """INSERT OR REPLACE INTO gmail_cache
                   (id, thread_id, subject, sender, body, category, priority,
                    is_read, received_at, cached_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    email_id, thread_id, subject, sender, body, category, priority,
                    int(is_read), received_at, datetime.now().isoformat(),
                ),
            )

    @staticmethod
    def get_all(limit: int = 50) -> list[dict[str, Any]]:
        with get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM gmail_cache ORDER BY received_at DESC LIMIT ?",
                (limit,),
            ).fetchall()
        return [dict(r) for r in rows]

    @staticmethod
    def get_unread(limit: int = 20) -> list[dict[str, Any]]:
        with get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM gmail_cache WHERE is_read = 0 ORDER BY received_at DESC LIMIT ?",
                (limit,),
            ).fetchall()
        return [dict(r) for r in rows]

    @staticmethod
    def search_by_text(query: str, limit: int = 20) -> list[dict[str, Any]]:
        pattern = f"%{query}%"
        with get_connection() as conn:
            rows = conn.execute(
                """SELECT * FROM gmail_cache
                   WHERE subject LIKE ? OR body LIKE ? OR sender LIKE ?
                   ORDER BY received_at DESC LIMIT ?""",
                (pattern, pattern, pattern, limit),
            ).fetchall()
        return [dict(r) for r in rows]
