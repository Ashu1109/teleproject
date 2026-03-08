from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

import psycopg2
import psycopg2.extras


class EventLog:
    """Simple event log entry (not a domain model, just for audit)."""

    __slots__ = ("log_id", "timestamp", "level", "source", "message", "details")

    def __init__(
        self,
        log_id: int | None,
        timestamp: datetime,
        level: str,
        source: str,
        message: str,
        details: str | None = None,
    ) -> None:
        self.log_id = log_id
        self.timestamp = timestamp
        self.level = level
        self.source = source
        self.message = message
        self.details = details


class LogRepository:
    """Repository for event log entries."""

    def __init__(self, conn: psycopg2.extensions.connection) -> None:
        self._conn = conn

    def _cursor(self) -> psycopg2.extras.RealDictCursor:
        return self._conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

    def _row_to_log(self, row: dict[str, Any]) -> EventLog:
        ts = row["timestamp"]
        if isinstance(ts, str):
            ts = datetime.fromisoformat(ts)
        return EventLog(
            log_id=row["log_id"],
            timestamp=ts,
            level=row["level"],
            source=row["source"],
            message=row["message"],
            details=row.get("details"),
        )

    def add(self, level: str, source: str, message: str, details: str | None = None) -> None:
        cur = self._cursor()
        cur.execute(
            """INSERT INTO event_logs (timestamp, level, source, message, details)
               VALUES (%s, %s, %s, %s, %s)""",
            (datetime.now(timezone.utc).isoformat(), level, source, message, details),
        )
        self._conn.commit()

    def find_recent(self, limit: int = 100) -> list[EventLog]:
        cur = self._cursor()
        cur.execute(
            "SELECT * FROM event_logs ORDER BY timestamp DESC LIMIT %s", (limit,)
        )
        return [self._row_to_log(row) for row in cur.fetchall()]

    def find_by_level(self, level: str, limit: int = 100) -> list[EventLog]:
        cur = self._cursor()
        cur.execute(
            "SELECT * FROM event_logs WHERE level = %s ORDER BY timestamp DESC LIMIT %s",
            (level, limit),
        )
        return [self._row_to_log(row) for row in cur.fetchall()]

    def search(self, query: str, limit: int = 100) -> list[EventLog]:
        cur = self._cursor()
        cur.execute(
            "SELECT * FROM event_logs WHERE message ILIKE %s ORDER BY timestamp DESC LIMIT %s",
            (f"%{query}%", limit),
        )
        return [self._row_to_log(row) for row in cur.fetchall()]
