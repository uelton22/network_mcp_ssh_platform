from __future__ import annotations

import asyncio
from unittest.mock import AsyncMock, MagicMock

from src.core.task_models import Task
from src.core.task_queue import TaskQueue
from src.core.worker import Worker


class TestWorker:
    def test_worker_id_generation(self):
        queue = MagicMock()
        redis_client = MagicMock()
        worker = Worker(queue, redis_client)
        assert worker.worker_id.startswith("worker-")

    def test_custom_worker_id(self):
        queue = MagicMock()
        redis_client = MagicMock()
        worker = Worker(queue, redis_client, worker_id="test-1")
        assert worker.worker_id == "test-1"

    def test_stats_initial(self):
        queue = MagicMock()
        redis_client = MagicMock()
        worker = Worker(queue, redis_client)
        stats = worker.stats
        assert stats["tasks_processed"] == 0
        assert stats["tasks_failed"] == 0
        assert stats["running"] is False

    def test_stop(self):
        queue = MagicMock()
        redis_client = MagicMock()
        worker = Worker(queue, redis_client)
        worker._running = True
        worker.stop()
        assert worker._running is False

    async def test_process_task_success(self):
        mock_redis = AsyncMock()
        mock_queue = AsyncMock(spec=TaskQueue)
        worker = Worker(
            mock_queue, mock_redis, worker_id="test",
        )
        task = Task(
            tool_name="get_interfaces",
            arguments={"device": "10.0.0.1"},
        )
        handler = AsyncMock(return_value={"interfaces": []})
        worker._tool_handler = handler
        await worker._process_task(task)
        assert worker._tasks_processed == 1
        mock_queue.complete.assert_called_once()

    async def test_process_task_failure(self):
        mock_redis = AsyncMock()
        mock_queue = AsyncMock(spec=TaskQueue)
        mock_queue.fail.return_value = False
        worker = Worker(
            mock_queue, mock_redis, worker_id="test",
        )
        task = Task(tool_name="fail_tool")
        handler = AsyncMock(side_effect=RuntimeError("boom"))
        worker._tool_handler = handler
        await worker._process_task(task)
        assert worker._tasks_failed == 1
        mock_queue.fail.assert_called_once()

    async def test_worker_run_and_stop(self):
        mock_redis = AsyncMock()
        mock_queue = AsyncMock(spec=TaskQueue)
        mock_queue.dequeue.return_value = None
        worker = Worker(
            mock_queue, mock_redis, worker_id="test",
        )

        async def stop_after_delay():
            await asyncio.sleep(0.2)
            worker.stop()

        stop_task = asyncio.create_task(stop_after_delay())
        await worker.run(poll_interval=0.05)
        await stop_task
        assert worker._running is False
