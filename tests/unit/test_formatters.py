from __future__ import annotations

from calldesk.bot.formatters import format_task_list_plain
from calldesk.models.task import Task, TaskCategory, TaskPriority


class TestFormatters:
    def test_empty_tasks(self) -> None:
        result = format_task_list_plain(())
        assert "No tasks" in result

    def test_single_task(self) -> None:
        tasks = (
            Task(
                task_id="1",
                job_id="j1",
                title="Fix the bug",
                assignee_name="John",
                priority=TaskPriority.HIGH,
                category=TaskCategory.DEV,
            ),
        )
        result = format_task_list_plain(tasks)
        assert "1 task" in result
        assert "Fix the bug" in result
        assert "John" in result
        assert "HIGH" in result

    def test_multiple_tasks_grouped_by_assignee(self) -> None:
        tasks = (
            Task(
                task_id="1", job_id="j1", title="Task A",
                assignee_name="Alice", priority=TaskPriority.LOW,
                category=TaskCategory.OTHER,
            ),
            Task(
                task_id="2", job_id="j1", title="Task B",
                assignee_name="Bob", priority=TaskPriority.HIGH,
                category=TaskCategory.SALES,
            ),
            Task(
                task_id="3", job_id="j1", title="Task C",
                assignee_name="Alice", priority=TaskPriority.MEDIUM,
                category=TaskCategory.FOLLOW_UP,
            ),
        )
        result = format_task_list_plain(tasks)
        assert "3 tasks" in result
        assert "Alice" in result
        assert "Bob" in result

    def test_task_with_deadline(self) -> None:
        tasks = (
            Task(
                task_id="1", job_id="j1", title="Send report",
                assignee_name="Jane", priority=TaskPriority.URGENT,
                category=TaskCategory.ADMIN, deadline="Friday EOD",
            ),
        )
        result = format_task_list_plain(tasks)
        assert "Friday EOD" in result

    def test_task_with_notes(self) -> None:
        tasks = (
            Task(
                task_id="1", job_id="j1", title="Review PR",
                assignee_name="Dev", priority=TaskPriority.MEDIUM,
                category=TaskCategory.DEV, notes="PR #42 on the auth module",
            ),
        )
        result = format_task_list_plain(tasks)
        assert "PR #42" in result
