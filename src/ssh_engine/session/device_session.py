from __future__ import annotations

import asyncio
import logging
from typing import Any

from src.ssh_engine.command.timeout import TimeoutManager
from src.ssh_engine.models import (
    CommandExecutionError,
    CommandResult,
    CommandTimeoutError,
    SSHError,
)
from src.ssh_engine.output.processor import OutputProcessor

logger = logging.getLogger(__name__)


class DeviceSession:
    """Single SSH connection wrapper with serialized command execution.

    Ensures only one command runs at a time on the underlying SSH channel,
    preventing race conditions on shared connections.
    """

    def __init__(
        self,
        conn: Any,
        vendor: str,
        device_id: str,
        timeout_manager: TimeoutManager,
        output_processor: OutputProcessor,
    ) -> None:
        self._conn = conn
        self._vendor = vendor
        self._device_id = device_id
        self._timeout_manager = timeout_manager
        self._output_processor = output_processor
        self._lock = asyncio.Lock()
        self._closed = False
        self._commands_executed = 0

    @property
    def is_alive(self) -> bool:
        if self._closed:
            return False
        try:
            return self._conn.isalive()
        except Exception:
            return False

    @property
    def commands_executed(self) -> int:
        return self._commands_executed

    async def execute(self, command: str, timeout: float | None = None) -> CommandResult:
        """Execute a command with serialized access to the SSH channel."""
        if self._closed:
            raise SSHError(f"Session for {self._device_id} is closed")

        effective_timeout = timeout or self._timeout_manager.get_timeout(command)

        async with self._lock:
            try:
                response = await self._conn.send_command(
                    command=command,
                    timeout_ops=effective_timeout,
                )
            except TimeoutError as exc:
                raise CommandTimeoutError(
                    f"Command '{command}' timed out after {effective_timeout}s"
                ) from exc
            except Exception as exc:
                self._closed = True
                raise CommandExecutionError(
                    f"Failed to execute '{command}': {exc}"
                ) from exc

            cleaned = self._output_processor.clean(
                raw_output=response.result,
                command=command,
                vendor=self._vendor,
            )
            self._commands_executed += 1

            if response.failed:
                logger.warning("Command '%s' returned failure on %s", command, self._device_id)

            return CommandResult(
                command=command,
                raw_output=cleaned,
                elapsed_time=response.elapsed_time,
                failed=response.failed,
            )

    async def close(self) -> None:
        """Mark session as closed. Connection lifecycle managed by pool."""
        self._closed = True
        logger.debug(
            "Session closed for %s (%d commands executed)",
            self._device_id,
            self._commands_executed,
        )
