from __future__ import annotations

import uuid

import pytest

from calldesk.models.employee import Employee
from calldesk.models.recording import AudioFile, JobStatus, ProcessingJob
from calldesk.models.task import Task, TaskCategory, TaskPriority


class TestModelsImmutability:
    def test_employee_is_frozen(self, sample_employee: Employee) -> None:
        with pytest.raises(AttributeError):
            sample_employee.full_name = "New Name"  # type: ignore[misc]

    def test_task_is_frozen(self, sample_task: Task) -> None:
        with pytest.raises(AttributeError):
            sample_task.title = "New Title"  # type: ignore[misc]

    def test_audio_file_is_frozen(self, sample_audio: AudioFile) -> None:
        with pytest.raises(AttributeError):
            sample_audio.file_id = "new_id"  # type: ignore[misc]

    def test_processing_job_is_frozen(self, sample_job: ProcessingJob) -> None:
        with pytest.raises(AttributeError):
            sample_job.status = JobStatus.COMPLETED  # type: ignore[misc]


class TestEnums:
    def test_job_status_values(self) -> None:
        assert JobStatus.PENDING.value == "pending"
        assert JobStatus.COMPLETED.value == "completed"
        assert JobStatus.FAILED.value == "failed"

    def test_task_priority_values(self) -> None:
        assert TaskPriority.LOW.value == "low"
        assert TaskPriority.URGENT.value == "urgent"

    def test_task_category_values(self) -> None:
        assert TaskCategory.FOLLOW_UP.value == "follow_up"
        assert TaskCategory.DEV.value == "dev"


class TestModelCreation:
    def test_employee_with_defaults(self) -> None:
        emp = Employee(employee_id="1", full_name="Test")
        assert emp.active is True
        assert emp.aliases == ()
        assert emp.telegram_username == ""

    def test_task_with_defaults(self) -> None:
        task = Task(task_id="1", job_id="1", title="Test", assignee_name="Nobody")
        assert task.priority == TaskPriority.MEDIUM
        assert task.category == TaskCategory.ACTION_ITEM
        assert task.deadline is None

    def test_processing_job_defaults(self) -> None:
        audio = AudioFile(file_id="f1", file_unique_id="u1")
        job = ProcessingJob(
            job_id="j1", chat_id=1, message_id=1, sender_name="User", audio=audio
        )
        assert job.status == JobStatus.PENDING
        assert job.transcript is None
        assert job.completed_at is None
