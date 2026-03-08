from __future__ import annotations

import logging
import uuid
from dataclasses import replace
from datetime import datetime, timezone
from pathlib import Path

from calldesk.db.repositories.employee_repo import EmployeeRepository
from calldesk.db.repositories.job_repo import JobRepository
from calldesk.db.repositories.log_repo import LogRepository
from calldesk.db.repositories.task_repo import TaskRepository
from calldesk.extraction.service import ExtractionService
from calldesk.matching.service import MatchingService
from calldesk.models.recording import AudioFile, JobStatus, ProcessingJob
from calldesk.models.task import Task
from calldesk.pipeline.cleanup import cleanup_audio_file
from calldesk.transcription.service import TranscriptionService

logger = logging.getLogger(__name__)

_MIME_TO_EXT = {
    "audio/ogg": "ogg",
    "audio/mpeg": "mp3",
    "audio/mp3": "mp3",
    "audio/mp4": "m4a",
    "audio/m4a": "m4a",
    "audio/x-m4a": "m4a",
    "audio/wav": "wav",
    "audio/x-wav": "wav",
    "audio/webm": "webm",
    "audio/opus": "ogg",
    "audio/flac": "flac",
    "audio/x-flac": "flac",
}


def _mime_to_ext(mime_type: str) -> str:
    """Convert a MIME type to a file extension Whisper accepts."""
    if not mime_type:
        return "ogg"
    return _MIME_TO_EXT.get(mime_type.lower(), "ogg")


class AudioProcessor:
    """Orchestrates the full audio processing pipeline."""

    def __init__(
        self,
        transcription_service: TranscriptionService,
        extraction_service: ExtractionService,
        matching_service: MatchingService,
        job_repo: JobRepository,
        task_repo: TaskRepository,
        employee_repo: EmployeeRepository,
        log_repo: LogRepository,
        temp_dir: Path,
    ) -> None:
        self._transcription = transcription_service
        self._extraction = extraction_service
        self._matching = matching_service
        self._job_repo = job_repo
        self._task_repo = task_repo
        self._employee_repo = employee_repo
        self._log_repo = log_repo
        self._temp_dir = temp_dir

    async def process(
        self,
        chat_id: int,
        message_id: int,
        sender_name: str,
        audio: AudioFile,
        download_func: object,
    ) -> tuple[ProcessingJob, tuple[Task, ...]]:
        """Run the full pipeline: download -> transcribe -> extract -> match -> store.

        Args:
            chat_id: Telegram chat ID
            message_id: Telegram message ID
            sender_name: Name of the sender
            audio: Audio file metadata
            download_func: Async callable that downloads the file to a path

        Returns:
            Tuple of (completed job, extracted tasks)
        """
        job_id = str(uuid.uuid4())
        job = ProcessingJob(
            job_id=job_id,
            chat_id=chat_id,
            message_id=message_id,
            sender_name=sender_name,
            audio=audio,
        )
        self._job_repo.create(job)
        self._log_repo.add("INFO", "pipeline", f"Job {job_id} created for chat {chat_id}")

        file_path: Path | None = None
        try:
            # Download
            self._job_repo.update_status(job_id, JobStatus.DOWNLOADING)
            self._temp_dir.mkdir(parents=True, exist_ok=True)
            file_ext = _mime_to_ext(audio.mime_type)
            file_path = self._temp_dir / f"{job_id}.{file_ext}"
            await download_func(file_path)  # type: ignore[operator]
            self._log_repo.add("INFO", "pipeline", f"Downloaded audio for job {job_id}")

            # Transcribe
            self._job_repo.update_status(job_id, JobStatus.TRANSCRIBING)
            result = await self._transcription.transcribe(file_path)
            transcript = result.text
            job = replace(job, transcript=transcript, status=JobStatus.TRANSCRIBING)
            self._job_repo.update(job)
            self._log_repo.add("INFO", "pipeline", f"Transcribed job {job_id}: {len(transcript)} chars")

            # Extract tasks
            self._job_repo.update_status(job_id, JobStatus.EXTRACTING)
            roster_names = tuple(e.full_name for e in self._employee_repo.find_active())
            tasks = await self._extraction.extract(transcript, job_id, roster_names, sender_name)
            self._log_repo.add("INFO", "pipeline", f"Extracted {len(tasks)} tasks for job {job_id}")

            # Match assignees
            self._job_repo.update_status(job_id, JobStatus.MATCHING)
            tasks = self._matching.resolve_assignees(tasks)

            # Store tasks
            self._task_repo.create_many(tasks)

            # Mark complete
            now = datetime.now(timezone.utc)
            job = replace(job, status=JobStatus.COMPLETED, completed_at=now, transcript=transcript)
            self._job_repo.update(job)
            self._log_repo.add("INFO", "pipeline", f"Job {job_id} completed: {len(tasks)} tasks")

            return job, tasks

        except Exception as exc:
            error_msg = str(exc)
            logger.error("Pipeline failed for job %s: %s", job_id, error_msg)
            failed_job = replace(
                job,
                status=JobStatus.FAILED,
                error_message=error_msg,
                completed_at=datetime.now(timezone.utc),
            )
            self._job_repo.update(failed_job)
            self._log_repo.add("ERROR", "pipeline", f"Job {job_id} failed: {error_msg}")
            raise

        finally:
            if file_path:
                cleanup_audio_file(file_path)
