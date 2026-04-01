from __future__ import annotations

import logging
from typing import Any

from src.ssh_engine.command.timeout import TimeoutManager
from src.ssh_engine.models import CommandExecutionError, CommandResult, CommandTimeoutError
from src.ssh_engine.output.processor import OutputProcessor

logger = logging.getLogger(__name__)


class CommandExecutor:
    """Execute CLI commands via Scrapli with proper error handling."""

    def __init__(
        self,
        timeout_manager: TimeoutManager | None = None,
        output_processor: OutputProcessor | None = None,
    ) -> None:
        self._timeout_manager = timeout_manager or TimeoutManager()
        self._output_processor = output_processor or OutputProcessor()

    async def execute(
        self,
        conn: Any,
        command: str,
        timeout: float | None = None,
        vendor: str | None = None,
    ) -> CommandResult:
        effective_timeout = timeout or self._timeout_manager.get_timeout(command)

        try:
            response = await conn.send_command(
                command=command,
                timeout_ops=effective_timeout,
            )
        except TimeoutError as exc:
            raise CommandTimeoutError(
                f"Command '{command}' timed out after {effective_timeout}s"
            ) from exc
        except Exception as exc:
            raise CommandExecutionError(
                f"Failed to execute '{command}': {exc}"
            ) from exc

        if response.failed:
            logger.warning("Command '%s' returned failure status", command)

        cleaned = self._output_processor.clean(
            raw_output=response.result,
            command=command,
            vendor=vendor,
        )

        return CommandResult(
            command=command,
            raw_output=cleaned,
            elapsed_time=response.elapsed_time,
            failed=response.failed,
        )

    async def execute_batch(
        self,
        conn: Any,
        commands: list[str],
        vendor: str | None = None,
    ) -> list[CommandResult]:
        results: list[CommandResult] = []
        for command in commands:
            result = await self.execute(conn, command, vendor=vendor)
            results.append(result)
        return results
