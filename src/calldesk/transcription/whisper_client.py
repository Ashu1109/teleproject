from __future__ import annotations

import logging
from pathlib import Path

from openai import AsyncOpenAI

from calldesk.retry.backoff import async_retry_with_backoff

logger = logging.getLogger(__name__)


class TranscriptionResult:
    """Immutable transcription result."""

    __slots__ = ("text", "language", "duration_seconds")

    def __init__(self, text: str, language: str | None, duration_seconds: float | None) -> None:
        object.__setattr__(self, "text", text)
        object.__setattr__(self, "language", language)
        object.__setattr__(self, "duration_seconds", duration_seconds)


class WhisperClient:
    """OpenAI Whisper client (direct API, not OpenRouter)."""

    def __init__(self, api_key: str, model: str = "whisper-1") -> None:
        self._client = AsyncOpenAI(api_key=api_key)
        self._model = model

    @async_retry_with_backoff(max_retries=3, base_delay=2.0)
    async def transcribe(self, file_path: Path) -> TranscriptionResult:
        """Transcribe an audio file using OpenAI Whisper API."""
        logger.info("Transcribing audio file: %s", file_path.name)

        with open(file_path, "rb") as audio_file:
            response = await self._client.audio.transcriptions.create(
                model=self._model,
                file=audio_file,
                response_format="verbose_json",
            )

        text = response.text if hasattr(response, "text") else str(response)
        language = getattr(response, "language", None)
        duration = getattr(response, "duration", None)

        logger.info("Transcription complete: %d chars", len(text))
        return TranscriptionResult(text=text, language=language, duration_seconds=duration)
