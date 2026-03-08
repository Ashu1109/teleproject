from __future__ import annotations

import logging
from pathlib import Path

logger = logging.getLogger(__name__)


def cleanup_audio_file(file_path: Path) -> None:
    """Delete a temporary audio file. Never raises — best-effort cleanup."""
    try:
        if file_path.exists():
            file_path.unlink()
            logger.info("Cleaned up audio file: %s", file_path.name)
    except Exception as exc:
        logger.error("Failed to clean up audio file %s: %s", file_path, exc)
