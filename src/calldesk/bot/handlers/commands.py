from __future__ import annotations

import logging

from telegram import Update
from telegram.ext import ContextTypes

from calldesk.bot.formatters import format_task_list_plain
from calldesk.db.repositories.job_repo import JobRepository
from calldesk.db.repositories.task_repo import TaskRepository

logger = logging.getLogger(__name__)

WELCOME_MESSAGE = """Welcome to CallDesk!

Send me an audio file or voice message of a call recording, and I'll extract actionable tasks from it.

Commands:
/help - Show this help message
/status - Check processing status
/tasks - View recent tasks
/roster - List registered employees (admin)
/addemployee - Add employee (admin)
/removeemployee - Remove employee (admin)
"""


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /start command."""
    if update.message:
        await update.message.reply_text(WELCOME_MESSAGE)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /help command."""
    if update.message:
        await update.message.reply_text(WELCOME_MESSAGE)


async def status_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /status command."""
    if not update.message:
        return

    job_repo: JobRepository = context.bot_data["job_repo"]  # type: ignore[index]
    status_counts = job_repo.count_by_status()

    if not status_counts:
        await update.message.reply_text("No recordings processed yet.")
        return

    lines = ["Processing Status:"]
    for status, count in sorted(status_counts.items()):
        lines.append(f"  {status}: {count}")

    recent = job_repo.find_recent(limit=3)
    if recent:
        lines.append("\nRecent recordings:")
        for job in recent:
            lines.append(
                f"  - {job.created_at.strftime('%Y-%m-%d %H:%M')} | "
                f"{job.status.value} | {job.sender_name}"
            )

    await update.message.reply_text("\n".join(lines))


async def tasks_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /tasks command — show recent tasks for this chat."""
    if not update.message:
        return

    job_repo: JobRepository = context.bot_data["job_repo"]  # type: ignore[index]
    task_repo: TaskRepository = context.bot_data["task_repo"]  # type: ignore[index]

    # Check if a specific job_id was provided
    args = context.args or []
    if args:
        job_id = args[0]
        tasks = task_repo.find_by_job_id(job_id)
        if not tasks:
            await update.message.reply_text(f"No tasks found for recording {job_id}")
            return
        await update.message.reply_text(format_task_list_plain(tasks))
        return

    # Show tasks from recent jobs in this chat
    recent_jobs = job_repo.find_by_chat_id(update.message.chat_id, limit=5)
    if not recent_jobs:
        await update.message.reply_text("No recordings processed in this chat yet.")
        return

    all_tasks: list = []
    for job in recent_jobs:
        all_tasks.extend(task_repo.find_by_job_id(job.job_id))

    if not all_tasks:
        await update.message.reply_text("No tasks extracted from recent recordings.")
        return

    await update.message.reply_text(format_task_list_plain(tuple(all_tasks[:20])))
