from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from typing import TYPE_CHECKING

from pydantic import BaseModel

if TYPE_CHECKING:
    from scrapli.driver.core import AsyncIOSXEDriver as AsyncScrapli


class Credentials(BaseModel):
    username: str
    password: str
    ssh_key: str | None = None


class SSHEngineConfig(BaseModel):
    max_connections_per_device: int = 1
    max_total_connections: int = 50
    idle_timeout: float = 60.0
    command_timeout: float = 30.0
    connect_timeout: float = 10.0


DEFAULT_VENDOR_LIMITS: dict[str, int] = {
    "huawei": 5,
    "datacom": 10,
}

DEFAULT_DEVICE_LIMIT: int = 1
DEFAULT_GLOBAL_LIMIT: int = 5


class RateLimiter:
    def __init__(
        self,
        vendor_limits: dict[str, int] | None = None,
        device_limit: int = DEFAULT_DEVICE_LIMIT,
        default_limit: int = DEFAULT_GLOBAL_LIMIT,
    ) -> None:
        self._vendor_limits = vendor_limits or dict(DEFAULT_VENDOR_LIMITS)
        self._device_limit = device_limit
        self._default_limit = default_limit
        self._vendor_semaphores: dict[str, asyncio.Semaphore] = {}
        self._device_semaphores: dict[str, asyncio.Semaphore] = {}

    def vendor_semaphore(self, vendor: str) -> asyncio.Semaphore:
        if vendor not in self._vendor_semaphores:
            limit = self._vendor_limits.get(vendor, self._default_limit)
            self._vendor_semaphores[vendor] = asyncio.Semaphore(limit)
        return self._vendor_semaphores[vendor]

    def device_semaphore(self, device_id: str) -> asyncio.Semaphore:
        if device_id not in self._device_semaphores:
            self._device_semaphores[device_id] = asyncio.Semaphore(self._device_limit)
        return self._device_semaphores[device_id]


class ConnectionState(StrEnum):
    IDLE = "idle"
    CONNECTING = "connecting"
    READY = "ready"
    EXECUTING = "executing"
    FAILED = "failed"
    STALE = "stale"
    ERROR = "error"
    DISCONNECTED = "disconnected"


@dataclass
class PooledConnection:
    device_id: str
    connection: AsyncScrapli
    vendor: str
    created_at: datetime = field(default_factory=datetime.now)
    last_used: datetime = field(default_factory=datetime.now)
    commands_executed: int = 0
    state: ConnectionState = ConnectionState.IDLE

    @property
    def is_healthy(self) -> bool:
        return self.state in (ConnectionState.IDLE, ConnectionState.READY)

    def touch(self) -> None:
        self.last_used = datetime.now()
        self.commands_executed += 1


class CommandResult(BaseModel):
    command: str
    raw_output: str
    elapsed_time: float = 0.0
    failed: bool = False


class SSHError(Exception):
    pass


class SSHConnectionError(SSHError):
    pass


class SSHAuthenticationError(SSHError):
    pass


class CommandTimeoutError(SSHError):
    pass


class CommandExecutionError(SSHError):
    pass
