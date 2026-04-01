from __future__ import annotations

import logging
from typing import Any

from src.ssh_engine.command.executor import CommandExecutor
from src.ssh_engine.command.retry import RetryHandler
from src.ssh_engine.command.timeout import TimeoutManager
from src.ssh_engine.connection.manager import ConnectionManager
from src.ssh_engine.connection.pool import ConnectionPool
from src.ssh_engine.models import (
    CommandResult,
    Credentials,
    RateLimiter,
    SSHConnectionError,
    SSHEngineConfig,
)
from src.ssh_engine.output.processor import OutputProcessor
from src.ssh_engine.session import DeviceSession, SessionInitializer

logger = logging.getLogger(__name__)


class SSHEngine:
    """Main facade for all SSH operations."""

    def __init__(self, config: SSHEngineConfig | None = None) -> None:
        self._config = config or SSHEngineConfig()

        self._pool = ConnectionPool(
            max_per_device=self._config.max_connections_per_device,
            max_total=self._config.max_total_connections,
            idle_timeout=self._config.idle_timeout,
            connect_timeout=self._config.connect_timeout,
        )

        self._rate_limiter = RateLimiter()
        self._initializer = SessionInitializer()
        self._timeout_manager = TimeoutManager()
        self._output_processor = OutputProcessor()

        self._manager = ConnectionManager(
            pool=self._pool,
            rate_limiter=self._rate_limiter,
            session_initializer=self._initializer,
        )

        self._executor = CommandExecutor(
            timeout_manager=self._timeout_manager,
            output_processor=self._output_processor,
        )

        self._retry_handler = RetryHandler()

    async def create_session(
        self,
        host: str,
        vendor: str,
        credentials: Credentials,
        device_id: str | None = None,
    ) -> DeviceSession:
        """Create a persistent session that holds a connection for multiple commands.

        The caller MUST release the session via release_session() when done.
        Preferred usage: through BaseDriver's __aenter__/__aexit__.
        """
        effective_device_id = device_id or host
        conn = await self._manager.get_connection(
            device_id=effective_device_id,
            vendor=vendor,
            host=host,
            credentials=credentials,
        )
        return DeviceSession(
            conn=conn,
            vendor=vendor,
            device_id=effective_device_id,
            timeout_manager=self._timeout_manager,
            output_processor=self._output_processor,
        )

    async def release_session(
        self,
        session: DeviceSession,
        device_id: str,
        vendor: str,
    ) -> None:
        """Release a session's connection back to the pool."""
        await session.close()
        await self._manager.release_connection(
            device_id=device_id,
            vendor=vendor,
            conn=session._conn,
        )

    async def execute_command(
        self,
        host: str,
        vendor: str,
        command: str,
        credentials: Credentials,
        device_id: str | None = None,
        timeout: float | None = None,
    ) -> CommandResult:
        """Execute a single command (acquire → execute → release)."""
        effective_device_id = device_id or host
        conn: Any = None

        try:
            conn = await self._manager.get_connection(
                device_id=effective_device_id,
                vendor=vendor,
                host=host,
                credentials=credentials,
            )

            result = await self._executor.execute(
                conn=conn,
                command=command,
                timeout=timeout,
                vendor=vendor,
            )
            return result

        except SSHConnectionError:
            logger.error("Connection failed to %s (%s)", effective_device_id, host)
            raise
        finally:
            if conn is not None:
                await self._manager.release_connection(
                    device_id=effective_device_id,
                    vendor=vendor,
                    conn=conn,
                )

    async def close_device(self, device_id: str) -> None:
        """Close all connections for a specific device."""
        await self._manager.close_device(device_id)

    async def shutdown(self) -> None:
        """Gracefully close all connections and clean up resources."""
        logger.info("SSHEngine shutting down...")
        await self._manager.shutdown()
        logger.info("SSHEngine shutdown complete")

    @property
    def pool_stats(self) -> dict[str, Any]:
        return self._pool.stats
