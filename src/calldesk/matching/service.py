from __future__ import annotations

import logging
from dataclasses import replace

from calldesk.db.repositories.employee_repo import EmployeeRepository
from calldesk.matching.fuzzy import find_best_match
from calldesk.models.task import Task

logger = logging.getLogger(__name__)


class MatchingService:
    """Resolves spoken names in tasks to registered employees."""

    def __init__(self, employee_repo: EmployeeRepository, threshold: int = 70) -> None:
        self._repo = employee_repo
        self._threshold = threshold

    def resolve_assignees(self, tasks: tuple[Task, ...]) -> tuple[Task, ...]:
        """Match task assignee names to employees and return updated tasks."""
        active_employees = self._repo.find_active()
        if not active_employees:
            logger.warning("No active employees in roster — all tasks will be unassigned")
            return tasks

        resolved = []
        for task in tasks:
            if task.assignee_name.lower() == "unassigned":
                resolved.append(task)
                continue

            match = find_best_match(task.assignee_name, active_employees, self._threshold)
            if match:
                logger.info(
                    "Matched '%s' -> '%s' (id=%s)",
                    task.assignee_name,
                    match.full_name,
                    match.employee_id,
                )
                updated = replace(task, assignee_id=match.employee_id)
                resolved.append(updated)
            else:
                logger.warning("No match found for assignee: '%s'", task.assignee_name)
                resolved.append(task)

        return tuple(resolved)
