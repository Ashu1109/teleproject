from __future__ import annotations

import pytest

from calldesk.extraction.parser import ParseError, parse_task_response
from calldesk.models.task import TaskCategory, TaskPriority


class TestParseTaskResponse:
    def test_valid_json_array(self) -> None:
        raw = '[{"title": "Do something", "assignee_name": "John", "priority": "high", "category": "action_item", "deadline": null, "notes": null}]'
        tasks = parse_task_response(raw, "job-1")
        assert len(tasks) == 1
        assert tasks[0].title == "Do something"
        assert tasks[0].assignee_name == "John"
        assert tasks[0].priority == TaskPriority.HIGH

    def test_json_in_code_block(self) -> None:
        raw = '```json\n[{"title": "Fix bug", "assignee_name": "Jane", "priority": "urgent", "category": "dev"}]\n```'
        tasks = parse_task_response(raw, "job-2")
        assert len(tasks) == 1
        assert tasks[0].priority == TaskPriority.URGENT
        assert tasks[0].category == TaskCategory.DEV

    def test_multiple_tasks(self) -> None:
        raw = """[
            {"title": "Task 1", "assignee_name": "A", "priority": "low", "category": "follow_up"},
            {"title": "Task 2", "assignee_name": "B", "priority": "medium", "category": "sales"}
        ]"""
        tasks = parse_task_response(raw, "job-3")
        assert len(tasks) == 2

    def test_empty_response_raises(self) -> None:
        with pytest.raises(ParseError, match="Empty response"):
            parse_task_response("", "job-4")

    def test_invalid_json_raises(self) -> None:
        with pytest.raises(ParseError, match="Invalid JSON"):
            parse_task_response("not json at all", "job-5")

    def test_not_array_raises(self) -> None:
        with pytest.raises(ParseError, match="Expected JSON array"):
            parse_task_response('{"title": "test"}', "job-6")

    def test_empty_title_skipped(self) -> None:
        raw = '[{"title": "", "assignee_name": "John", "priority": "low", "category": "other"}]'
        with pytest.raises(ParseError, match="Failed to parse"):
            parse_task_response(raw, "job-7")

    def test_missing_assignee_defaults_to_unassigned(self) -> None:
        raw = '[{"title": "Something", "priority": "medium", "category": "other"}]'
        tasks = parse_task_response(raw, "job-8")
        assert tasks[0].assignee_name == "Unassigned"

    def test_unknown_priority_defaults_to_medium(self) -> None:
        raw = '[{"title": "Task", "assignee_name": "X", "priority": "critical", "category": "other"}]'
        tasks = parse_task_response(raw, "job-9")
        assert tasks[0].priority == TaskPriority.MEDIUM

    def test_partial_parse_returns_valid_tasks(self) -> None:
        raw = """[
            {"title": "Valid task", "assignee_name": "A", "priority": "high", "category": "dev"},
            {"title": "", "assignee_name": "B", "priority": "low", "category": "other"}
        ]"""
        tasks = parse_task_response(raw, "job-10")
        assert len(tasks) == 1
        assert tasks[0].title == "Valid task"

    def test_json_with_preamble_text(self) -> None:
        raw = 'Here are the tasks:\n[{"title": "Call client", "assignee_name": "Bob", "priority": "high", "category": "follow_up"}]'
        tasks = parse_task_response(raw, "job-11")
        assert len(tasks) == 1
