from __future__ import annotations

import uuid

import pytest

from calldesk.models.employee import Employee
from calldesk.models.recording import AudioFile, ProcessingJob
from calldesk.models.task import Task, TaskCategory, TaskPriority


@pytest.fixture
def sample_employee() -> Employee:
    return Employee(
        employee_id=str(uuid.uuid4()),
        full_name="John Smith",
        telegram_username="johnsmith",
        role="Developer",
        aliases=("Johnny", "JS"),
    )


@pytest.fixture
def sample_employees() -> tuple[Employee, ...]:
    return (
        Employee(
            employee_id=str(uuid.uuid4()),
            full_name="John Smith",
            telegram_username="johnsmith",
            role="Developer",
            aliases=("Johnny", "JS"),
        ),
        Employee(
            employee_id=str(uuid.uuid4()),
            full_name="Jane Doe",
            telegram_username="janedoe",
            role="Designer",
            aliases=("Janey",),
        ),
        Employee(
            employee_id=str(uuid.uuid4()),
            full_name="Bob Wilson",
            telegram_username="bobwilson",
            role="Sales",
            aliases=("Bobby",),
        ),
    )


@pytest.fixture
def sample_audio() -> AudioFile:
    return AudioFile(
        file_id="test_file_id_123",
        file_unique_id="test_unique_123",
        file_size=1024 * 100,
        duration_seconds=60,
        mime_type="audio/ogg",
    )


@pytest.fixture
def sample_job(sample_audio: AudioFile) -> ProcessingJob:
    return ProcessingJob(
        job_id=str(uuid.uuid4()),
        chat_id=12345,
        message_id=67890,
        sender_name="Test User",
        audio=sample_audio,
    )


@pytest.fixture
def sample_task() -> Task:
    return Task(
        task_id=str(uuid.uuid4()),
        job_id=str(uuid.uuid4()),
        title="Follow up with client",
        assignee_name="John Smith",
        priority=TaskPriority.HIGH,
        category=TaskCategory.FOLLOW_UP,
        deadline="end of week",
        notes="Discussed in the morning call",
    )


@pytest.fixture
def sample_tasks() -> tuple[Task, ...]:
    job_id = str(uuid.uuid4())
    return (
        Task(
            task_id=str(uuid.uuid4()),
            job_id=job_id,
            title="Follow up with client",
            assignee_name="John Smith",
            priority=TaskPriority.HIGH,
            category=TaskCategory.FOLLOW_UP,
            deadline="end of week",
        ),
        Task(
            task_id=str(uuid.uuid4()),
            job_id=job_id,
            title="Update the design mockups",
            assignee_name="Jane Doe",
            priority=TaskPriority.MEDIUM,
            category=TaskCategory.DESIGN,
        ),
        Task(
            task_id=str(uuid.uuid4()),
            job_id=job_id,
            title="Send pricing proposal",
            assignee_name="Bob Wilson",
            priority=TaskPriority.URGENT,
            category=TaskCategory.SALES,
            deadline="tomorrow",
        ),
    )


@pytest.fixture
def sample_transcript() -> str:
    return (
        "Alright, so John, I need you to follow up with the client by end of week. "
        "Jane, can you update the design mockups for the landing page? "
        "And Bob, please send the pricing proposal to the Acme team by tomorrow. "
        "That's urgent. Let's circle back on Monday."
    )
