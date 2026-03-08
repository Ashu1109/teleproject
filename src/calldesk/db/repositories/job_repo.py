from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

import psycopg2
import psycopg2.extras

from calldesk.db.repositories.base import Repository
from calldesk.models.recording import AudioFile, JobStatus, ProcessingJob


class JobRepository(Repository[ProcessingJob]):
    """Repository for processing job records."""

    def __init__(self, conn: psycopg2.extensions.connection) -> None:
        self._conn = conn

    def _row_to_job(self, row: dict[str, Any]) -> ProcessingJob:
        created_at = row["created_at"]
        if isinstance(created_at, str):
            created_at = datetime.fromisoformat(created_at)

        completed_at = row.get("completed_at")
        if isinstance(completed_at, str):
            completed_at = datetime.fromisoformat(completed_at)

        return ProcessingJob(
            job_id=row["job_id"],
            chat_id=row["chat_id"],
            message_id=row["message_id"],
            sender_name=row["sender_name"],
            audio=AudioFile(
                file_id=row["file_id"],
                file_unique_id=row["file_unique_id"],
                file_size=row.get("file_size", 0) or 0,
                duration_seconds=row.get("duration_seconds", 0) or 0,
                mime_type=row.get("mime_type", "") or "",
            ),
            status=JobStatus(row["status"]),
            transcript=row.get("transcript"),
            error_message=row.get("error_message"),
            created_at=created_at,
            completed_at=completed_at,
        )

    def _cursor(self) -> psycopg2.extras.RealDictCursor:
        return self._conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

    def find_all(self) -> tuple[ProcessingJob, ...]:
        cur = self._cursor()
        cur.execute("SELECT * FROM processing_jobs ORDER BY created_at DESC")
        return tuple(self._row_to_job(row) for row in cur.fetchall())

    def find_by_id(self, entity_id: str) -> ProcessingJob | None:
        cur = self._cursor()
        cur.execute("SELECT * FROM processing_jobs WHERE job_id = %s", (entity_id,))
        row = cur.fetchone()
        return self._row_to_job(row) if row else None

    def find_recent(self, limit: int = 20) -> tuple[ProcessingJob, ...]:
        cur = self._cursor()
        cur.execute(
            "SELECT * FROM processing_jobs ORDER BY created_at DESC LIMIT %s",
            (limit,),
        )
        return tuple(self._row_to_job(row) for row in cur.fetchall())

    def find_by_status(self, status: JobStatus) -> tuple[ProcessingJob, ...]:
        cur = self._cursor()
        cur.execute(
            "SELECT * FROM processing_jobs WHERE status = %s ORDER BY created_at DESC",
            (status.value,),
        )
        return tuple(self._row_to_job(row) for row in cur.fetchall())

    def find_by_chat_id(self, chat_id: int, limit: int = 10) -> tuple[ProcessingJob, ...]:
        cur = self._cursor()
        cur.execute(
            "SELECT * FROM processing_jobs WHERE chat_id = %s ORDER BY created_at DESC LIMIT %s",
            (chat_id, limit),
        )
        return tuple(self._row_to_job(row) for row in cur.fetchall())

    def create(self, entity: ProcessingJob) -> ProcessingJob:
        cur = self._cursor()
        cur.execute(
            """INSERT INTO processing_jobs
               (job_id, chat_id, message_id, sender_name, file_id, file_unique_id,
                file_size, duration_seconds, mime_type, status, transcript,
                error_message, created_at, completed_at)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
            (
                entity.job_id,
                entity.chat_id,
                entity.message_id,
                entity.sender_name,
                entity.audio.file_id,
                entity.audio.file_unique_id,
                entity.audio.file_size,
                entity.audio.duration_seconds,
                entity.audio.mime_type,
                entity.status.value,
                entity.transcript,
                entity.error_message,
                entity.created_at.isoformat(),
                entity.completed_at.isoformat() if entity.completed_at else None,
            ),
        )
        self._conn.commit()
        return entity

    def update(self, entity: ProcessingJob) -> ProcessingJob:
        cur = self._cursor()
        cur.execute(
            """UPDATE processing_jobs
               SET status = %s, transcript = %s, error_message = %s, completed_at = %s
               WHERE job_id = %s""",
            (
                entity.status.value,
                entity.transcript,
                entity.error_message,
                entity.completed_at.isoformat() if entity.completed_at else None,
                entity.job_id,
            ),
        )
        self._conn.commit()
        return entity

    def update_status(self, job_id: str, status: JobStatus) -> None:
        cur = self._cursor()
        completed_at = (
            datetime.now(timezone.utc).isoformat()
            if status in (JobStatus.COMPLETED, JobStatus.FAILED)
            else None
        )
        cur.execute(
            "UPDATE processing_jobs SET status = %s, completed_at = %s WHERE job_id = %s",
            (status.value, completed_at, job_id),
        )
        self._conn.commit()

    def delete(self, entity_id: str) -> bool:
        cur = self._cursor()
        cur.execute("DELETE FROM processing_jobs WHERE job_id = %s", (entity_id,))
        deleted = cur.rowcount > 0
        self._conn.commit()
        return deleted

    def count_by_status(self) -> dict[str, int]:
        cur = self._cursor()
        cur.execute("SELECT status, COUNT(*) as cnt FROM processing_jobs GROUP BY status")
        return {row["status"]: row["cnt"] for row in cur.fetchall()}
