from __future__ import annotations

import logging
from typing import Any

from src.ssh_engine.connection.pool import ConnectionPool
from src.ssh_engine.models import Credentials, RateLimiter
from src.ssh_engine.session.initializer import SessionInitializer

logger = logging.getLogger(__name__)


class ConnectionManager:
    """High-level connection lifecycle management with rate limiting."""

    def __init__(
        self,
        pool: ConnectionPool,
        rate_limiter: RateLimiter,
        session_initializer: SessionInitializer | None = None,
    ) -> None:
        self._pool = pool
        self._rate_limiter = rate_limiter
        self._initializer = session_initializer or SessionInitializer()
        self._initialized_devices: set[str] = set()

    async def get_connection(
        self,
        device_id: str,
        vendor: str,
        host: str,
        credentials: Credentials,
    ) -> Any:
        """Acquire a connection with rate limiting and session initialization."""
        vendor_sem = self._rate_limiter.vendor_semaphore(vendor)
        device_sem = self._rate_limiter.device_semaphore(device_id)

        await vendor_sem.acquire()
        try:
            await device_sem.acquire()
            try:
                conn = await self._pool.acquire(
                    device_id=device_id,
                    vendor=vendor,
                    host=host,
                    username=credentials.username,
                    password=credentials.password,
                )

                if device_id not in self._initialized_devices:
                    await self._initializer.initialize(conn, vendor)
                    self._initialized_devices.add(device_id)

                return conn
            except Exception:
                device_sem.release()
                raise
        except Exception:
            vendor_sem.release()
            raise

    async def release_connection(
        self,
        device_id: str,
        vendor: str,
        conn: Any,
    ) -> None:
        """Release connection and semaphores."""
        await self._pool.release(device_id, conn)
        self._rate_limiter.device_semaphore(device_id).release()
        self._rate_limiter.vendor_semaphore(vendor).release()

    async def close_device(self, device_id: str) -> None:
        """Close all connections for a device."""
        self._initialized_devices.discard(device_id)
        await self._pool.close_device(device_id)

    async def shutdown(self) -> None:
        """Close all connections and clean up."""
        self._initialized_devices.clear()
        await self._pool.close_all()
        logger.info("ConnectionManager shutdown complete")
