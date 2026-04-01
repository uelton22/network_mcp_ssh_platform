from __future__ import annotations

import logging
from collections.abc import Callable
from typing import Any

from tenacity import (
    RetryCallState,
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
    wait_fixed,
)

from src.ssh_engine.models import CommandTimeoutError, SSHConnectionError

logger = logging.getLogger(__name__)


def _log_retry(retry_state: RetryCallState) -> None:
    exception = retry_state.outcome.exception() if retry_state.outcome else None
    logger.warning(
        "Retry attempt %d for %s: %s",
        retry_state.attempt_number,
        retry_state.fn.__name__ if retry_state.fn else "unknown",
        exception,
    )


class RetryHandler:
    """Configurable retry logic for SSH operations."""

    @staticmethod
    def with_reconnect(max_attempts: int = 3) -> Callable[..., Any]:
        """Decorator for retrying on connection failures with exponential backoff."""
        return retry(
            stop=stop_after_attempt(max_attempts),
            wait=wait_exponential(multiplier=1, min=1, max=30),
            retry=retry_if_exception_type(SSHConnectionError),
            before_sleep=_log_retry,
            reraise=True,
        )

    @staticmethod
    def with_timeout(max_attempts: int = 2) -> Callable[..., Any]:
        """Decorator for retrying on command timeouts with fixed wait."""
        return retry(
            stop=stop_after_attempt(max_attempts),
            wait=wait_fixed(5),
            retry=retry_if_exception_type(CommandTimeoutError),
            before_sleep=_log_retry,
            reraise=True,
        )

    @staticmethod
    def with_full_retry(max_attempts: int = 3) -> Callable[..., Any]:
        """Decorator for retrying on both connection and timeout failures."""
        return retry(
            stop=stop_after_attempt(max_attempts),
            wait=wait_exponential(multiplier=1, min=1, max=30),
            retry=retry_if_exception_type((SSHConnectionError, CommandTimeoutError)),
            before_sleep=_log_retry,
            reraise=True,
        )
