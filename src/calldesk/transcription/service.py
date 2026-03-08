from __future__ import annotations

import asyncio
import logging
from pathlib import Path

from calldesk.transcription.whisper_client import TranscriptionResult, WhisperClient

logger = logging.getLogger(__name__)

SUPPORTED_FORMATS = frozenset({"ogg", "mp3", "m4a", "wav", "opus", "oga", "webm", "flac", "mp4", "mpeg", "mpga"})


class TranscriptionError(Exception):
    """Raised when transcription fails."""


async def _convert_to_mp3(file_path: Path) -> Path:
    """Convert any audio file to mp3 using ffmpeg for Whisper compatibility."""
    output_path = file_path.with_suffix(".mp3")
    proc = await asyncio.create_subprocess_exec(
        "ffmpeg", "-i", str(file_path), "-y", "-ar", "16000", "-ac", "1",
        "-c:a", "libmp3lame", "-q:a", "4", str(output_path),
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    _, stderr = await proc.communicate()
    if proc.returncode != 0:
        raise TranscriptionError(f"ffmpeg conversion failed: {stderr.decode()[-200:]}")
    logger.info("Converted %s -> %s", file_path.name, output_path.name)
    return output_path


class TranscriptionService:
    """Orchestrates audio validation and transcription."""

    def __init__(self, whisper_client: WhisperClient) -> None:
        self._client = whisper_client

    async def transcribe(self, file_path: Path) -> TranscriptionResult:
        """Validate, convert if needed, and transcribe an audio file."""
        if not file_path.exists():
            raise TranscriptionError(f"Audio file not found: {file_path}")

        file_size_mb = file_path.stat().st_size / (1024 * 1024)
        if file_size_mb > 25:
            raise TranscriptionError(
                f"Audio file too large ({file_size_mb:.1f}MB). Maximum is 25MB."
            )

        # Always convert to mp3 via ffmpeg to ensure Whisper compatibility
        converted_path: Path | None = None
        try:
            converted_path = await _convert_to_mp3(file_path)
            return await self._client.transcribe(converted_path)
        except TranscriptionError:
            raise
        except Exception as exc:
            raise TranscriptionError(f"Transcription failed: {exc}") from exc
        finally:
            # Clean up converted file
            if converted_path and converted_path.exists() and converted_path != file_path:
                try:
                    converted_path.unlink()
                except Exception:
                    pass
