from __future__ import annotations

import enum
from dataclasses import dataclass, field
from datetime import datetime, timezone


class TaskPriority(enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class TaskCategory(enum.Enum):
    FOLLOW_UP = "follow_up"
    ACTION_ITEM = "action_item"
    DECISION = "decision"
    QUESTION = "question"
    DEV = "dev"
    DESIGN = "design"
    SALES = "sales"
    ADMIN = "admin"
    OTHER = "other"


@dataclass(frozen=True)
class Task:
    task_id: str
    job_id: str
    title: str
    assignee_name: str
    assignee_id: str | None = None
    deadline: str | None = None
    priority: TaskPriority = TaskPriority.MEDIUM
    category: TaskCategory = TaskCategory.ACTION_ITEM
    notes: str | None = None
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
