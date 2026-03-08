from __future__ import annotations

import json
import logging
import re
import uuid
from typing import Any

from calldesk.models.task import Task, TaskCategory, TaskPriority

logger = logging.getLogger(__name__)


class ParseError(Exception):
    """Raised when task response parsing fails."""


_PRIORITY_MAP = {
    "low": TaskPriority.LOW,
    "medium": TaskPriority.MEDIUM,
    "high": TaskPriority.HIGH,
    "urgent": TaskPriority.URGENT,
}

_CATEGORY_MAP = {
    "follow_up": TaskCategory.FOLLOW_UP,
    "action_item": TaskCategory.ACTION_ITEM,
    "decision": TaskCategory.DECISION,
    "question": TaskCategory.QUESTION,
    "dev": TaskCategory.DEV,
    "design": TaskCategory.DESIGN,
    "sales": TaskCategory.SALES,
    "admin": TaskCategory.ADMIN,
    "other": TaskCategory.OTHER,
}


def _extract_json(raw: str) -> str:
    """Extract JSON array from response, handling markdown code blocks."""
    # Try to find JSON in code blocks first
    code_block = re.search(r"```(?:json)?\s*\n?(.*?)\n?```", raw, re.DOTALL)
    if code_block:
        return code_block.group(1).strip()

    # Try to find a JSON array directly
    bracket_match = re.search(r"\[.*\]", raw, re.DOTALL)
    if bracket_match:
        return bracket_match.group(0)

    return raw.strip()


def _parse_single_task(data: dict[str, Any], job_id: str) -> Task | None:
    """Parse a single task dict into a Task model. Returns None on failure."""
    try:
        title = str(data.get("title", "")).strip()
        if not title:
            logger.warning("Skipping task with empty title")
            return None

        assignee = str(data.get("assignee_name", "Unassigned")).strip()
        if not assignee:
            assignee = "Unassigned"

        priority_str = str(data.get("priority", "medium")).lower()
        priority = _PRIORITY_MAP.get(priority_str, TaskPriority.MEDIUM)

        category_str = str(data.get("category", "action_item")).lower()
        category = _CATEGORY_MAP.get(category_str, TaskCategory.OTHER)

        deadline = data.get("deadline")
        if deadline is not None:
            deadline = str(deadline).strip() or None

        notes = data.get("notes")
        if notes is not None:
            notes = str(notes).strip() or None

        return Task(
            task_id=str(uuid.uuid4()),
            job_id=job_id,
            title=title[:200],
            assignee_name=assignee,
            deadline=deadline,
            priority=priority,
            category=category,
            notes=notes[:500] if notes else None,
        )
    except Exception as exc:
        logger.warning("Failed to parse task: %s — %s", data, exc)
        return None


def parse_task_response(raw_response: str, job_id: str) -> tuple[Task, ...]:
    """Parse Claude's raw response into a tuple of Task models.

    Handles: JSON arrays, markdown code blocks, partial parse failures.
    Raises ParseError only if no tasks could be extracted at all.
    """
    if not raw_response.strip():
        raise ParseError("Empty response from task extraction")

    json_str = _extract_json(raw_response)

    try:
        parsed = json.loads(json_str)
    except json.JSONDecodeError as exc:
        raise ParseError(f"Invalid JSON in response: {exc}") from exc

    if not isinstance(parsed, list):
        raise ParseError(f"Expected JSON array, got {type(parsed).__name__}")

    tasks = []
    for item in parsed:
        if isinstance(item, dict):
            task = _parse_single_task(item, job_id)
            if task is not None:
                tasks.append(task)

    if not tasks and parsed:
        raise ParseError(f"Failed to parse any of {len(parsed)} task(s) from response")

    return tuple(tasks)
