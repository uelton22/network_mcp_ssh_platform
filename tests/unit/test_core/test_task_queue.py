from __future__ import annotations

import os

import pytest
import redis.asyncio as redis

from src.core.task_models import Task, TaskPriority, TaskStatus
from src.core.task_queue import TaskQueue


@pytest.fixture
async def redis_client():
    url = os.getenv("REDIS_URL", "redis://localhost:6379")
    client = redis.from_url(url, decode_responses=True)
    yield client
    await client.flushdb()
    await client.aclose()


@pytest.fixture
async def queue(redis_client):
    return TaskQueue(redis_client)


class TestTaskQueue:
    async def test_enqueue_and_dequeue(self, queue):
        task = Task(
            tool_name="get_interfaces",
            arguments={"device": "10.0.0.1"},
        )
        await queue.enqueue(task)
        dequeued = await queue.dequeue()
        assert dequeued is not None
        assert dequeued.tool_name == "get_interfaces"
        assert dequeued.status == TaskStatus.RUNNING

    async def test_dequeue_empty(self, queue):
        result = await queue.dequeue()
        assert result is None

    async def test_priority_ordering(self, queue):
        low = Task(
            tool_name="low_task", priority=TaskPriority.LOW,
        )
        high = Task(
            tool_name="high_task", priority=TaskPriority.HIGH,
        )
        critical = Task(
            tool_name="critical_task",
            priority=TaskPriority.CRITICAL,
        )
        await queue.enqueue(low)
        await queue.enqueue(high)
        await queue.enqueue(critical)
        first = await queue.dequeue()
        second = await queue.dequeue()
        third = await queue.dequeue()
        assert first.tool_name == "critical_task"
        assert second.tool_name == "high_task"
        assert third.tool_name == "low_task"

    async def test_complete_task(self, queue):
        task = Task(tool_name="test_tool")
        await queue.enqueue(task)
        dequeued = await queue.dequeue()
        await queue.complete(dequeued.task_id, {"success": True})
        completed = await queue.get_task(dequeued.task_id)
        assert completed.status == TaskStatus.COMPLETED
        assert completed.result == {"success": True}

    async def test_fail_with_retry(self, queue):
        task = Task(tool_name="test_tool", max_retries=3)
        await queue.enqueue(task)
        dequeued = await queue.dequeue()
        moved_to_dlq = await queue.fail(
            dequeued.task_id, "error",
        )
        assert moved_to_dlq is False
        assert await queue.queue_size() == 1

    async def test_fail_moves_to_dlq(self, queue):
        task = Task(tool_name="test_tool", max_retries=1)
        await queue.enqueue(task)
        dequeued = await queue.dequeue()
        moved = await queue.fail(dequeued.task_id, "final error")
        assert moved is True
        assert await queue.dlq_size() == 1

    async def test_queue_size(self, queue):
        assert await queue.queue_size() == 0
        await queue.enqueue(Task(tool_name="t1"))
        await queue.enqueue(Task(tool_name="t2"))
        assert await queue.queue_size() == 2

    async def test_get_task(self, queue):
        task = Task(tool_name="test_tool")
        await queue.enqueue(task)
        retrieved = await queue.get_task(task.task_id)
        assert retrieved is not None
        assert retrieved.tool_name == "test_tool"

    async def test_get_nonexistent_task(self, queue):
        result = await queue.get_task("nonexistent")
        assert result is None

    async def test_dlq_tasks(self, queue):
        task = Task(tool_name="bad_tool", max_retries=1)
        await queue.enqueue(task)
        dequeued = await queue.dequeue()
        await queue.fail(
            dequeued.task_id, "permanent error",
        )
        dlq_tasks = await queue.get_dlq_tasks()
        assert len(dlq_tasks) == 1
        assert dlq_tasks[0].status == TaskStatus.DEAD
