from __future__ import annotations

import asyncio
import json
import logging
import signal
import uuid
from datetime import datetime
from typing import Any

import redis.asyncio as redis

from src.core.task_queue import TaskQueue

logger = logging.getLogger(__name__)


class Worker:
    HEARTBEAT_PREFIX = "worker"
    HEARTBEAT_INTERVAL = 5

    def __init__(
        self,
        queue: TaskQueue,
        redis_client: redis.Redis,
        worker_id: str | None = None,
    ) -> None:
        self._queue = queue
        self._redis = redis_client
        self.worker_id = worker_id or f"worker-{uuid.uuid4().hex[:8]}"
        self._running = False
        self._current_task_id: str | None = None
        self._tasks_processed = 0
        self._tasks_failed = 0
        self._started_at: datetime | None = None
        self._tool_handler: Any = None

    def _heartbeat_key(self) -> str:
        return f"{self.HEARTBEAT_PREFIX}:{self.worker_id}"

    async def _send_heartbeat(self) -> None:
        data = {
            "worker_id": self.worker_id,
            "status": "busy" if self._current_task_id else "idle",
            "current_task": self._current_task_id,
            "tasks_processed": self._tasks_processed,
            "tasks_failed": self._tasks_failed,
            "started_at": self._started_at.isoformat() if self._started_at else None,
            "last_heartbeat": datetime.now().isoformat(),
        }
        await self._redis.setex(
            self._heartbeat_key(),
            self.HEARTBEAT_INTERVAL * 3,
            json.dumps(data),
        )

    async def _heartbeat_loop(self) -> None:
        while self._running:
            await self._send_heartbeat()
            await asyncio.sleep(self.HEARTBEAT_INTERVAL)

    async def _process_task(self, task: Any) -> None:
        self._current_task_id = task.task_id
        task.worker_id = self.worker_id
        try:
            if self._tool_handler:
                result = await self._tool_handler(
                    task.tool_name, task.arguments,
                )
                if isinstance(result, list) and result:
                    result = json.loads(result[0].text)
            else:
                result = {"status": "no_handler"}
            await self._queue.complete(task.task_id, result)
            self._tasks_processed += 1
            logger.info(
                "Worker %s completed task %s",
                self.worker_id, task.task_id,
            )
        except Exception as e:
            moved_to_dlq = await self._queue.fail(
                task.task_id, str(e),
            )
            self._tasks_failed += 1
            if moved_to_dlq:
                logger.warning(
                    "Task %s moved to DLQ after %d retries",
                    task.task_id, task.max_retries,
                )
            else:
                logger.info(
                    "Task %s will be retried (attempt %d)",
                    task.task_id, task.retries + 1,
                )
        finally:
            self._current_task_id = None

    async def run(
        self,
        poll_interval: float = 0.5,
        tool_handler: Any = None,
    ) -> None:
        self._running = True
        self._started_at = datetime.now()
        self._tool_handler = tool_handler
        logger.info("Worker %s started", self.worker_id)

        heartbeat = asyncio.create_task(self._heartbeat_loop())
        try:
            while self._running:
                task = await self._queue.dequeue()
                if task is None:
                    await asyncio.sleep(poll_interval)
                    continue
                await self._process_task(task)
        finally:
            self._running = False
            heartbeat.cancel()
            await self._redis.delete(self._heartbeat_key())
            logger.info(
                "Worker %s stopped (processed=%d, failed=%d)",
                self.worker_id,
                self._tasks_processed,
                self._tasks_failed,
            )

    def stop(self) -> None:
        logger.info(
            "Worker %s received stop signal", self.worker_id,
        )
        self._running = False

    def setup_signal_handlers(self) -> None:
        for sig in (signal.SIGTERM, signal.SIGINT):
            signal.signal(sig, lambda s, f: self.stop())

    @property
    def stats(self) -> dict:
        return {
            "worker_id": self.worker_id,
            "running": self._running,
            "current_task": self._current_task_id,
            "tasks_processed": self._tasks_processed,
            "tasks_failed": self._tasks_failed,
            "started_at": self._started_at.isoformat() if self._started_at else None,
        }


async def get_active_workers(
    client: redis.Redis,
) -> list[dict]:
    workers = []
    async for key in client.scan_iter(
        match=f"{Worker.HEARTBEAT_PREFIX}:*", count=100,
    ):
        data = await client.get(key)
        if data:
            workers.append(json.loads(data))
    return workers
