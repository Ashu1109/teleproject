from __future__ import annotations

import logging

from calldesk.extraction.claude_client import ClaudeClient
from calldesk.extraction.parser import ParseError, parse_task_response
from calldesk.models.task import Task

logger = logging.getLogger(__name__)


class ExtractionError(Exception):
    """Raised when task extraction fails."""


class ExtractionService:
    """Orchestrates task extraction from transcripts."""

    def __init__(self, claude_client: ClaudeClient) -> None:
        self._client = claude_client

    async def extract(
        self,
        transcript: str,
        job_id: str,
        roster_names: tuple[str, ...] = (),
        sender_name: str = "Unknown",
    ) -> tuple[Task, ...]:
        """Extract tasks from a transcript."""
        if not transcript.strip():
            raise ExtractionError("Cannot extract tasks from empty transcript")

        try:
            raw_response = await self._client.extract_tasks(
                transcript, roster_names, sender_name
            )
        except Exception as exc:
            raise ExtractionError(f"API call failed: {exc}") from exc

        try:
            return parse_task_response(raw_response, job_id)
        except ParseError as exc:
            raise ExtractionError(f"Failed to parse tasks: {exc}") from exc
