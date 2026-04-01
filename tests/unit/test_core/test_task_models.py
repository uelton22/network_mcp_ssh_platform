from __future__ import annotations

from src.core.task_models import (
    PRIORITY_SCORES,
    Task,
    TaskPriority,
    TaskStatus,
)


class TestTaskModels:
    def test_task_defaults(self):
        task = Task(tool_name="get_interfaces")
        assert task.tool_name == "get_interfaces"
        assert task.priority == TaskPriority.NORMAL
        assert task.status == TaskStatus.PENDING
        assert task.retries == 0
        assert task.max_retries == 3
        assert task.task_id is not None

    def test_task_with_arguments(self):
        task = Task(
            tool_name="get_interfaces",
            arguments={"device": "10.0.0.1"},
            priority=TaskPriority.HIGH,
        )
        assert task.arguments["device"] == "10.0.0.1"
        assert task.priority == TaskPriority.HIGH

    def test_task_score(self):
        task = Task(
            tool_name="test",
            priority=TaskPriority.CRITICAL,
        )
        assert task.score >= PRIORITY_SCORES[TaskPriority.CRITICAL]

    def test_task_serialization(self):
        task = Task(
            tool_name="test", arguments={"key": "val"},
        )
        data = task.model_dump_json()
        restored = Task.model_validate_json(data)
        assert restored.tool_name == task.tool_name
        assert restored.task_id == task.task_id

    def test_priority_scores(self):
        assert (
            PRIORITY_SCORES[TaskPriority.CRITICAL]
            > PRIORITY_SCORES[TaskPriority.HIGH]
        )
        assert (
            PRIORITY_SCORES[TaskPriority.HIGH]
            > PRIORITY_SCORES[TaskPriority.NORMAL]
        )
        assert (
            PRIORITY_SCORES[TaskPriority.NORMAL]
            > PRIORITY_SCORES[TaskPriority.LOW]
        )

    def test_unique_task_ids(self):
        t1 = Task(tool_name="test")
        t2 = Task(tool_name="test")
        assert t1.task_id != t2.task_id
