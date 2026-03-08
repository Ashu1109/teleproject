from __future__ import annotations

import logging
import uuid

from telegram import Update
from telegram.ext import ContextTypes

from calldesk.db.repositories.employee_repo import EmployeeRepository
from calldesk.models.employee import Employee

logger = logging.getLogger(__name__)


def _is_admin(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    """Check if the user is an admin."""
    admin_ids: frozenset[int] = context.bot_data.get("admin_ids", frozenset())  # type: ignore[assignment]
    user = update.message.from_user if update.message else None
    if not user:
        return False
    # If no admins configured, allow all users
    if not admin_ids:
        return True
    return user.id in admin_ids


async def roster_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /roster command — list all employees."""
    if not update.message:
        return

    if not _is_admin(update, context):
        await update.message.reply_text("This command is restricted to admins.")
        return

    repo: EmployeeRepository = context.bot_data["employee_repo"]  # type: ignore[index]
    employees = repo.find_all()

    if not employees:
        await update.message.reply_text("No employees registered. Use /addemployee to add one.")
        return

    lines = [f"Employee Roster ({len(employees)}):"]
    for emp in employees:
        status = "Active" if emp.active else "Inactive"
        username = f"@{emp.telegram_username}" if emp.telegram_username else "no username"
        lines.append(f"  - {emp.full_name} ({username}) [{status}]")

    await update.message.reply_text("\n".join(lines))


async def add_employee_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /addemployee command — add a new employee.

    Usage: /addemployee Full Name @username
    """
    if not update.message:
        return

    if not _is_admin(update, context):
        await update.message.reply_text("This command is restricted to admins.")
        return

    args = context.args or []
    if len(args) < 1:
        await update.message.reply_text("Usage: /addemployee Full Name @username")
        return

    # Parse name and optional username
    username = ""
    name_parts = []
    for arg in args:
        if arg.startswith("@"):
            username = arg.lstrip("@")
        else:
            name_parts.append(arg)

    full_name = " ".join(name_parts)
    # If only a @username was given, use the username as the name
    if not full_name and username:
        full_name = username
    if not full_name:
        await update.message.reply_text("Usage: /addemployee Full Name @username")
        return

    repo: EmployeeRepository = context.bot_data["employee_repo"]  # type: ignore[index]
    employee = Employee(
        employee_id=str(uuid.uuid4()),
        full_name=full_name,
        telegram_username=username,
    )
    repo.create(employee)

    await update.message.reply_text(f"Added employee: {full_name}")


async def remove_employee_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /removeemployee command — remove an employee by name.

    Usage: /removeemployee Full Name
    """
    if not update.message:
        return

    if not _is_admin(update, context):
        await update.message.reply_text("This command is restricted to admins.")
        return

    args = context.args or []
    if not args:
        await update.message.reply_text("Usage: /removeemployee Full Name")
        return

    full_name = " ".join(args)
    repo: EmployeeRepository = context.bot_data["employee_repo"]  # type: ignore[index]
    matches = repo.search(full_name)

    if not matches:
        await update.message.reply_text(f"No employee found matching: {full_name}")
        return

    if len(matches) > 1:
        names = ", ".join(m.full_name for m in matches)
        await update.message.reply_text(
            f"Multiple matches found: {names}\nPlease be more specific."
        )
        return

    employee = matches[0]
    repo.delete(employee.employee_id)
    await update.message.reply_text(f"Removed employee: {employee.full_name}")
