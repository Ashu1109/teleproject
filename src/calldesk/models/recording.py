from __future__ import annotations

import enum
from dataclasses import dataclass, field
from datetime import datetime, timezone


class JobStatus(enum.Enum):
    PENDING = "pending"
    DOWNLOADING = "downloading"
    TRANSCRIBING = "transcribing"
    EXTRACTING = "extracting"
    MATCHING = "matching"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass(frozen=True)
class AudioFile:
    file_id: str
    file_unique_id: str
    file_size: int = 0
    duration_seconds: int = 0
    mime_type: str = ""
    file_path: str | None = None


@dataclass(frozen=True)
class ProcessingJob:
    job_id: str
    chat_id: int
    message_id: int
    sender_name: str
    audio: AudioFile
    status: JobStatus = JobStatus.PENDING
    transcript: str | None = None
    error_message: str | None = None
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    completed_at: datetime | None = None
