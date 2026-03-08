from __future__ import annotations

import logging

from telegram.ext import Application, CommandHandler, MessageHandler, filters

from calldesk.bot.handlers.audio import audio_handler
from calldesk.bot.handlers.commands import (
    help_command,
    start_command,
    status_command,
    tasks_command,
)
from calldesk.bot.handlers.errors import error_handler
from calldesk.bot.handlers.roster import (
    add_employee_command,
    remove_employee_command,
    roster_command,
)
from calldesk.config import Config
from calldesk.db.repositories.employee_repo import EmployeeRepository
from calldesk.db.repositories.job_repo import JobRepository
from calldesk.db.repositories.task_repo import TaskRepository
from calldesk.pipeline.processor import AudioProcessor

logger = logging.getLogger(__name__)


def create_bot(
    config: Config,
    processor: AudioProcessor,
    job_repo: JobRepository,
    task_repo: TaskRepository,
    employee_repo: EmployeeRepository,
) -> Application:  # type: ignore[type-arg]
    """Create and configure the Telegram bot application."""
    app = (
        Application.builder()
        .token(config.telegram_bot_token.get_secret_value())
        .build()
    )

    # Store shared dependencies in bot_data
    app.bot_data["processor"] = processor  # type: ignore[index]
    app.bot_data["job_repo"] = job_repo  # type: ignore[index]
    app.bot_data["task_repo"] = task_repo  # type: ignore[index]
    app.bot_data["employee_repo"] = employee_repo  # type: ignore[index]
    app.bot_data["admin_ids"] = config.admin_ids  # type: ignore[index]

    # Register command handlers
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("status", status_command))
    app.add_handler(CommandHandler("tasks", tasks_command))
    app.add_handler(CommandHandler("roster", roster_command))
    app.add_handler(CommandHandler("addemployee", add_employee_command))
    app.add_handler(CommandHandler("removeemployee", remove_employee_command))

    # Register audio handler (voice, audio files, audio documents)
    app.add_handler(
        MessageHandler(
            filters.VOICE | filters.AUDIO | filters.Document.AUDIO,
            audio_handler,
        )
    )

    # Register error handler
    app.add_error_handler(error_handler)

    logger.info("Bot configured with %d handlers", len(app.handlers[0]))
    return app
