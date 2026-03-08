from __future__ import annotations

from calldesk.models.task import Task, TaskPriority

_PRIORITY_LABELS = {
    TaskPriority.LOW: "Low",
    TaskPriority.MEDIUM: "Medium",
    TaskPriority.HIGH: "HIGH",
    TaskPriority.URGENT: "URGENT",
}


def _escape_md(text: str) -> str:
    """Escape special characters for Telegram MarkdownV2."""
    special = r"_*[]()~`>#+-=|{}.!"
    result = []
    for char in text:
        if char in special:
            result.append(f"\\{char}")
        else:
            result.append(char)
    return "".join(result)


def format_task_list(tasks: tuple[Task, ...], include_header: bool = True) -> str:
    """Format tasks as a Telegram MarkdownV2 message."""
    if not tasks:
        return _escape_md("No tasks were extracted from this recording.")

    lines = []

    if include_header:
        count = len(tasks)
        header = f"Extracted {count} task{'s' if count != 1 else ''}:"
        lines.append(f"*{_escape_md(header)}*")
        lines.append("")

    # Group tasks by assignee
    by_assignee: dict[str, list[Task]] = {}
    for task in tasks:
        name = task.assignee_name or "Unassigned"
        by_assignee.setdefault(name, []).append(task)

    for assignee, assignee_tasks in by_assignee.items():
        lines.append(f"*{_escape_md(assignee)}*")
        for task in assignee_tasks:
            priority_label = _PRIORITY_LABELS.get(task.priority, "Medium")
            title = _escape_md(task.title)
            priority = _escape_md(f"[{priority_label}]")

            line = f"  {priority} {title}"
            lines.append(line)

            if task.deadline:
                lines.append(f"    Deadline: {_escape_md(task.deadline)}")
            if task.notes:
                lines.append(f"    {_escape_md(task.notes)}")

        lines.append("")

    return "\n".join(lines).strip()


def format_task_list_plain(tasks: tuple[Task, ...]) -> str:
    """Format tasks as plain text (no Markdown escaping)."""
    if not tasks:
        return "No tasks were extracted from this recording."

    lines = []
    count = len(tasks)
    lines.append(f"Extracted {count} task{'s' if count != 1 else ''}:")
    lines.append("")

    by_assignee: dict[str, list[Task]] = {}
    for task in tasks:
        name = task.assignee_name or "Unassigned"
        by_assignee.setdefault(name, []).append(task)

    for assignee, assignee_tasks in by_assignee.items():
        lines.append(f">> {assignee}")
        for i, task in enumerate(assignee_tasks, 1):
            priority_label = _PRIORITY_LABELS.get(task.priority, "Medium")
            lines.append(f"  {i}. [{priority_label}] {task.title}")
            if task.deadline:
                lines.append(f"     Deadline: {task.deadline}")
            if task.notes:
                lines.append(f"     Note: {task.notes}")
        lines.append("")

    return "\n".join(lines).strip()
