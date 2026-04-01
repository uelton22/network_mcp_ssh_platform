from __future__ import annotations

import asyncio
import logging
from datetime import datetime

from src.core.task_models import Task, TaskPriority
from src.core.task_queue import TaskQueue

logger = logging.getLogger(__name__)


class ScheduledJob:
    def __init__(
        self,
        name: str,
        tool_name: str,
        arguments: dict,
        interval_seconds: int,
        priority: TaskPriority = TaskPriority.NORMAL,
    ) -> None:
        self.name = name
        self.tool_name = tool_name
        self.arguments = arguments
        self.interval_seconds = interval_seconds
        self.priority = priority
        self.last_run: datetime | None = None
        self.enabled: bool = True


class TaskScheduler:
    def __init__(self, queue: TaskQueue) -> None:
        self._queue = queue
        self._jobs: dict[str, ScheduledJob] = {}
        self._running = False

    def add_job(self, job: ScheduledJob) -> None:
        self._jobs[job.name] = job

    def remove_job(self, name: str) -> bool:
        return self._jobs.pop(name, None) is not None

    def list_jobs(self) -> list[ScheduledJob]:
        return list(self._jobs.values())

    async def _tick(self) -> int:
        now = datetime.now()
        enqueued = 0
        for job in self._jobs.values():
            if not job.enabled:
                continue
            if job.last_run is None or (
                now - job.last_run
            ).total_seconds() >= job.interval_seconds:
                task = Task(
                    tool_name=job.tool_name,
                    arguments=job.arguments,
                    priority=job.priority,
                )
                await self._queue.enqueue(task)
                job.last_run = now
                enqueued += 1
                logger.debug(
                    "Scheduled job '%s' enqueued", job.name,
                )
        return enqueued

    async def run(self, tick_interval: float = 1.0) -> None:
        self._running = True
        logger.info("TaskScheduler started")
        while self._running:
            await self._tick()
            await asyncio.sleep(tick_interval)

    def stop(self) -> None:
        self._running = False
        logger.info("TaskScheduler stopping")
