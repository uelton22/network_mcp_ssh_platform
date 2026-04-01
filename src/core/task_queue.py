from __future__ import annotations

from datetime import datetime

import redis.asyncio as redis

from src.core.task_models import PRIORITY_SCORES, Task, TaskStatus


class TaskQueue:
    QUEUE_KEY = "queue:tasks"
    DLQ_KEY = "queue:dlq"
    TASK_PREFIX = "task"

    def __init__(self, client: redis.Redis) -> None:
        self._client = client

    def _task_key(self, task_id: str) -> str:
        return f"{self.TASK_PREFIX}:{task_id}"

    async def enqueue(self, task: Task) -> str:
        score = PRIORITY_SCORES.get(task.priority, 50)
        task_data = task.model_dump_json()
        await self._client.set(
            self._task_key(task.task_id), task_data,
        )
        await self._client.zadd(
            self.QUEUE_KEY, {task.task_id: -score},
        )
        return task.task_id

    async def dequeue(self) -> Task | None:
        result = await self._client.zpopmin(self.QUEUE_KEY, count=1)
        if not result:
            return None
        task_id = result[0][0]
        task_data = await self._client.get(self._task_key(task_id))
        if not task_data:
            return None
        task = Task.model_validate_json(task_data)
        task.status = TaskStatus.RUNNING
        task.started_at = datetime.now()
        await self._client.set(
            self._task_key(task.task_id),
            task.model_dump_json(),
        )
        return task

    async def complete(
        self, task_id: str, result: dict,
    ) -> None:
        task_data = await self._client.get(
            self._task_key(task_id),
        )
        if not task_data:
            return
        task = Task.model_validate_json(task_data)
        task.status = TaskStatus.COMPLETED
        task.completed_at = datetime.now()
        task.result = result
        await self._client.set(
            self._task_key(task_id),
            task.model_dump_json(),
        )

    async def fail(self, task_id: str, error: str) -> bool:
        """Mark as failed. Returns True if moved to DLQ."""
        task_data = await self._client.get(
            self._task_key(task_id),
        )
        if not task_data:
            return False
        task = Task.model_validate_json(task_data)
        task.retries += 1
        if task.retries >= task.max_retries:
            task.status = TaskStatus.DEAD
            task.error = error
            await self._client.set(
                self._task_key(task_id),
                task.model_dump_json(),
            )
            await self._client.lpush(
                self.DLQ_KEY, task.task_id,
            )
            return True
        task.status = TaskStatus.RETRYING
        task.error = error
        await self._client.set(
            self._task_key(task_id),
            task.model_dump_json(),
        )
        score = PRIORITY_SCORES.get(task.priority, 50)
        await self._client.zadd(
            self.QUEUE_KEY, {task.task_id: -score},
        )
        return False

    async def get_task(self, task_id: str) -> Task | None:
        data = await self._client.get(self._task_key(task_id))
        if not data:
            return None
        return Task.model_validate_json(data)

    async def queue_size(self) -> int:
        return await self._client.zcard(self.QUEUE_KEY)

    async def dlq_size(self) -> int:
        return await self._client.llen(self.DLQ_KEY)

    async def get_dlq_tasks(
        self, limit: int = 50,
    ) -> list[Task]:
        task_ids = await self._client.lrange(
            self.DLQ_KEY, 0, limit - 1,
        )
        tasks = []
        for tid in task_ids:
            task = await self.get_task(tid)
            if task:
                tasks.append(task)
        return tasks
