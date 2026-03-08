from __future__ import annotations

import logging
from pathlib import Path

from telegram import Update
from telegram.ext import ContextTypes

from calldesk.bot.formatters import format_task_list_plain
from calldesk.models.recording import AudioFile
from calldesk.pipeline.processor import AudioProcessor

logger = logging.getLogger(__name__)

SUPPORTED_FORMATS = frozenset({"ogg", "mp3", "m4a", "wav", "opus", "oga", "webm", "audio/ogg"})


def _get_audio_info(update: Update) -> AudioFile | None:
    """Extract audio file info from a Telegram message."""
    msg = update.message
    if not msg:
        return None

    # Voice message
    if msg.voice:
        return AudioFile(
            file_id=msg.voice.file_id,
            file_unique_id=msg.voice.file_unique_id,
            file_size=msg.voice.file_size or 0,
            duration_seconds=msg.voice.duration,
            mime_type=msg.voice.mime_type or "audio/ogg",
        )

    # Audio file
    if msg.audio:
        return AudioFile(
            file_id=msg.audio.file_id,
            file_unique_id=msg.audio.file_unique_id,
            file_size=msg.audio.file_size or 0,
            duration_seconds=msg.audio.duration,
            mime_type=msg.audio.mime_type or "",
        )

    # Document (audio sent as file)
    if msg.document and msg.document.mime_type and "audio" in msg.document.mime_type:
        return AudioFile(
            file_id=msg.document.file_id,
            file_unique_id=msg.document.file_unique_id,
            file_size=msg.document.file_size or 0,
            mime_type=msg.document.mime_type or "",
        )

    return None


async def audio_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle incoming audio messages."""
    if not update.message:
        return

    audio = _get_audio_info(update)
    if not audio:
        await update.message.reply_text(
            "Please send an audio file or voice message. "
            "Supported formats: OGG, MP3, M4A, WAV, OPUS."
        )
        return

    # Validate file size (50MB Telegram limit)
    if audio.file_size > 50 * 1024 * 1024:
        await update.message.reply_text("Audio file is too large. Maximum size is 50MB.")
        return

    # Acknowledge receipt
    status_msg = await update.message.reply_text(
        "Audio received. Processing your recording...\n"
        "This may take up to 60 seconds."
    )

    processor: AudioProcessor = context.bot_data["processor"]  # type: ignore[index]
    sender = update.message.from_user
    sender_name = sender.first_name if sender else "Unknown"

    async def download_file(dest: Path) -> None:
        """Download the Telegram file to a local path."""
        tg_file = await context.bot.get_file(audio.file_id)
        await tg_file.download_to_drive(str(dest))

    try:
        job, tasks = await processor.process(
            chat_id=update.message.chat_id,
            message_id=update.message.message_id,
            sender_name=sender_name,
            audio=audio,
            download_func=download_file,
        )

        result_text = format_task_list_plain(tasks)
        await status_msg.edit_text(result_text)

    except Exception as exc:
        logger.error("Failed to process audio: %s", exc)
        await status_msg.edit_text(
            "Sorry, I couldn't process this recording. Please try again.\n"
            f"Error: {str(exc)[:200]}"
        )
