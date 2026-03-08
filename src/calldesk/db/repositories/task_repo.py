from __future__ import annotations

from datetime import datetime
from typing import Any

import psycopg2
import psycopg2.extras

from calldesk.db.repositories.base import Repository
from calldesk.models.task import Task, TaskCategory, TaskPriority


class TaskRepository(Repository[Task]):
    """Repository for extracted task records."""

    def __init__(self, conn: psycopg2.extensions.connection) -> None:
        self._conn = conn

    def _row_to_task(self, row: dict[str, Any]) -> Task:
        created_at = row["created_at"]
        if isinstance(created_at, str):
            created_at = datetime.fromisoformat(created_at)

        return Task(
            task_id=row["task_id"],
            job_id=row["job_id"],
            title=row["title"],
            assignee_name=row["assignee_name"],
            assignee_id=row.get("assignee_id"),
            deadline=row.get("deadline"),
            priority=TaskPriority(row.get("priority", "medium")),
            category=TaskCategory(row.get("category", "action_item")),
            notes=row.get("notes"),
            created_at=created_at,
        )

    def _cursor(self) -> psycopg2.extras.RealDictCursor:
        return self._conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

    def find_all(self) -> tuple[Task, ...]:
        cur = self._cursor()
        cur.execute("SELECT * FROM tasks ORDER BY created_at DESC")
        return tuple(self._row_to_task(row) for row in cur.fetchall())

    def find_by_id(self, entity_id: str) -> Task | None:
        cur = self._cursor()
        cur.execute("SELECT * FROM tasks WHERE task_id = %s", (entity_id,))
        row = cur.fetchone()
        return self._row_to_task(row) if row else None

    def find_by_job_id(self, job_id: str) -> tuple[Task, ...]:
        cur = self._cursor()
        cur.execute("SELECT * FROM tasks WHERE job_id = %s ORDER BY created_at", (job_id,))
        return tuple(self._row_to_task(row) for row in cur.fetchall())

    def find_by_assignee(self, assignee_id: str) -> tuple[Task, ...]:
        cur = self._cursor()
        cur.execute(
            "SELECT * FROM tasks WHERE assignee_id = %s ORDER BY created_at DESC",
            (assignee_id,),
        )
        return tuple(self._row_to_task(row) for row in cur.fetchall())

    def create(self, entity: Task) -> Task:
        cur = self._cursor()
        cur.execute(
            """INSERT INTO tasks
               (task_id, job_id, title, assignee_name, assignee_id, deadline,
                priority, category, notes, created_at)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
            (
                entity.task_id,
                entity.job_id,
                entity.title,
                entity.assignee_name,
                entity.assignee_id,
                entity.deadline,
                entity.priority.value,
                entity.category.value,
                entity.notes,
                entity.created_at.isoformat(),
            ),
        )
        self._conn.commit()
        return entity

    def create_many(self, tasks: tuple[Task, ...]) -> tuple[Task, ...]:
        cur = self._cursor()
        for task in tasks:
            cur.execute(
                """INSERT INTO tasks
                   (task_id, job_id, title, assignee_name, assignee_id, deadline,
                    priority, category, notes, created_at)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
                (
                    task.task_id,
                    task.job_id,
                    task.title,
                    task.assignee_name,
                    task.assignee_id,
                    task.deadline,
                    task.priority.value,
                    task.category.value,
                    task.notes,
                    task.created_at.isoformat(),
                ),
            )
        self._conn.commit()
        return tasks

    def update(self, entity: Task) -> Task:
        cur = self._cursor()
        cur.execute(
            """UPDATE tasks
               SET title = %s, assignee_name = %s, assignee_id = %s,
                   deadline = %s, priority = %s, category = %s, notes = %s
               WHERE task_id = %s""",
            (
                entity.title,
                entity.assignee_name,
                entity.assignee_id,
                entity.deadline,
                entity.priority.value,
                entity.category.value,
                entity.notes,
                entity.task_id,
            ),
        )
        self._conn.commit()
        return entity

    def delete(self, entity_id: str) -> bool:
        cur = self._cursor()
        cur.execute("DELETE FROM tasks WHERE task_id = %s", (entity_id,))
        deleted = cur.rowcount > 0
        self._conn.commit()
        return deleted
