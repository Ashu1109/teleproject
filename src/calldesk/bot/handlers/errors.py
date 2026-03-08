from __future__ import annotations

import logging

from telegram import Update
from telegram.ext import ContextTypes

logger = logging.getLogger(__name__)


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Global error handler for the bot."""
    logger.error("Bot error: %s", context.error, exc_info=context.error)

    if isinstance(update, Update) and update.message:
        await update.message.reply_text(
            "An unexpected error occurred. Please try again later."
        )
