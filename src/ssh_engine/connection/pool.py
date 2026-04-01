from __future__ import annotations

import asyncio
import logging
from datetime import datetime
from typing import Any

from src.ssh_engine.models import (
    ConnectionState,
    PooledConnection,
    SSHConnectionError,
)

logger = logging.getLogger(__name__)

_background_tasks: set[asyncio.Task[Any]] = set()

SCRAPLI_PLATFORM_MAP: dict[str, str] = {
    "huawei": "huawei_vrp",
    "datacom": "datacom_dmos",
}


class ConnectionPool:
    """Async connection pool: 1 connection per device, health check, active cleanup."""

    def __init__(
        self,
        max_per_device: int = 1,
        max_total: int = 50,
        idle_timeout: float = 60.0,
        connect_timeout: float = 10.0,
        cleanup_interval: float = 30.0,
    ) -> None:
        self._max_per_device = max_per_device
        self._max_total = max_total
        self._idle_timeout = idle_timeout
        self._connect_timeout = connect_timeout
        self._cleanup_interval = cleanup_interval
        self._pools: dict[str, list[PooledConnection]] = {}
        self._lock = asyncio.Lock()
        self._total_connections = 0
        self._cleanup_task: asyncio.Task[None] | None = None

    def start_cleanup(self) -> None:
        """Start the periodic cleanup task (call from an async context)."""
        if self._cleanup_task is None or self._cleanup_task.done():
            self._cleanup_task = asyncio.create_task(self._periodic_cleanup())

    async def _periodic_cleanup(self) -> None:
        """Background task that closes stale idle connections."""
        while True:
            try:
                await asyncio.sleep(self._cleanup_interval)
                async with self._lock:
                    self._evict_stale_connections()
            except asyncio.CancelledError:
                break
            except Exception:
                logger.debug("Cleanup cycle error", exc_info=True)

    async def acquire(
        self,
        device_id: str,
        vendor: str,
        host: str,
        username: str,
        password: str,
    ) -> Any:
        """Get or create a connection from the pool."""
        async with self._lock:
            conn = self._get_healthy_connection(device_id)
            if conn is not None:
                conn.state = ConnectionState.READY
                conn.touch()
                logger.debug("Reusing pooled connection for %s", device_id)
                return conn.connection

            self._evict_stale_connections()

            if self._total_connections >= self._max_total:
                self._evict_lru()

            device_pool = self._pools.get(device_id, [])
            if len(device_pool) >= self._max_per_device:
                oldest = min(device_pool, key=lambda c: c.last_used)
                await self._close_connection(oldest)
                device_pool.remove(oldest)
                self._total_connections -= 1

        new_conn = await self._create_connection(
            device_id, vendor, host, username, password
        )
        async with self._lock:
            if device_id not in self._pools:
                self._pools[device_id] = []
            self._pools[device_id].append(new_conn)
            self._total_connections += 1
            self.start_cleanup()

        return new_conn.connection

    async def release(self, device_id: str, conn: Any) -> None:
        """Return connection to pool, marking it idle."""
        async with self._lock:
            device_pool = self._pools.get(device_id, [])
            for pooled in device_pool:
                if pooled.connection is conn:
                    pooled.state = ConnectionState.IDLE
                    pooled.touch()
                    logger.debug("Released connection back to pool for %s", device_id)
                    return
            logger.warning("Released connection not found in pool for %s", device_id)

    async def close_device(self, device_id: str) -> None:
        """Close all connections for a specific device."""
        async with self._lock:
            device_pool = self._pools.pop(device_id, [])
            for pooled in device_pool:
                await self._close_connection(pooled)
                self._total_connections -= 1
            if device_pool:
                logger.debug("Closed %d connection(s) for %s", len(device_pool), device_id)

    async def close_all(self) -> None:
        """Close all connections gracefully."""
        if self._cleanup_task and not self._cleanup_task.done():
            self._cleanup_task.cancel()
            try:
                await self._cleanup_task
            except asyncio.CancelledError:
                pass

        async with self._lock:
            total_closed = 0
            for device_id, device_pool in self._pools.items():
                for pooled in device_pool:
                    await self._close_connection(pooled)
                    total_closed += 1
            self._pools.clear()
            self._total_connections = 0
            logger.info("Pool shutdown: closed %d connection(s)", total_closed)

    @property
    def stats(self) -> dict[str, Any]:
        return {
            "total_connections": self._total_connections,
            "max_total": self._max_total,
            "max_per_device": self._max_per_device,
            "devices": len(self._pools),
            "per_device": {
                device_id: len(conns) for device_id, conns in self._pools.items()
            },
        }

    def _get_healthy_connection(self, device_id: str) -> PooledConnection | None:
        """Find an idle connection that is still alive."""
        device_pool = self._pools.get(device_id, [])
        for pooled in device_pool:
            if pooled.state != ConnectionState.IDLE or not pooled.is_healthy:
                continue
            try:
                if pooled.connection.isalive():
                    return pooled
            except Exception:
                pass
            pooled.state = ConnectionState.STALE
            logger.debug("Marked stale connection for %s (health check failed)", device_id)
        return None

    def _evict_stale_connections(self) -> None:
        now = datetime.now()
        for device_id in list(self._pools.keys()):
            device_pool = self._pools[device_id]
            to_remove = [
                c for c in device_pool
                if (
                    c.state == ConnectionState.STALE
                    or (
                        c.state == ConnectionState.IDLE
                        and (now - c.last_used).total_seconds() > self._idle_timeout
                    )
                )
            ]
            for conn in to_remove:
                device_pool.remove(conn)
                self._total_connections -= 1
                task = asyncio.create_task(self._close_connection(conn))
                _background_tasks.add(task)
                task.add_done_callback(_background_tasks.discard)
                logger.debug("Evicted connection for %s (stale/idle)", device_id)
            if not device_pool:
                del self._pools[device_id]

    def _evict_lru(self) -> None:
        all_idle: list[tuple[str, PooledConnection]] = []
        for device_id, device_pool in self._pools.items():
            for pooled in device_pool:
                if pooled.state == ConnectionState.IDLE:
                    all_idle.append((device_id, pooled))

        if not all_idle:
            return

        all_idle.sort(key=lambda x: x[1].last_used)
        device_id, lru_conn = all_idle[0]
        self._pools[device_id].remove(lru_conn)
        if not self._pools[device_id]:
            del self._pools[device_id]
        self._total_connections -= 1
        task = asyncio.create_task(self._close_connection(lru_conn))
        _background_tasks.add(task)
        task.add_done_callback(_background_tasks.discard)
        logger.debug("LRU eviction: closed connection for %s", device_id)

    async def _create_connection(
        self,
        device_id: str,
        vendor: str,
        host: str,
        username: str,
        password: str,
    ) -> PooledConnection:
        from scrapli import AsyncScrapli

        platform = SCRAPLI_PLATFORM_MAP.get(vendor, "linux")
        try:
            conn = AsyncScrapli(
                host=host,
                auth_username=username,
                auth_password=password,
                auth_strict_key=False,
                transport="asyncssh",
                platform=platform,
                timeout_socket=self._connect_timeout,
                timeout_transport=60.0,
            )
            await conn.open()
            logger.info("Opened SSH connection to %s (%s)", device_id, host)
        except Exception as exc:
            raise SSHConnectionError(
                f"Failed to connect to {device_id} ({host}): {exc}"
            ) from exc

        return PooledConnection(
            device_id=device_id,
            connection=conn,
            vendor=vendor,
            state=ConnectionState.READY,
        )

    @staticmethod
    async def _close_connection(pooled: PooledConnection) -> None:
        pooled.state = ConnectionState.DISCONNECTED
        try:
            await pooled.connection.close()
        except Exception:
            logger.debug("Error closing connection for %s", pooled.device_id, exc_info=True)
