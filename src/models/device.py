from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import Field

from src.models.base import NetworkModel


class Device(NetworkModel):
    id: str
    hostname: str
    vendor: Literal["huawei", "datacom"]
    platform: str
    model: str
    firmware_version: str
    serial_number: str | None = None
    management_ip: str
    site: str | None = None
    role: str | None = None
    cpu_usage: float | None = None
    memory_usage: float | None = None
    uptime: str | None = None
    last_collected: datetime | None = None
    status: Literal["reachable", "unreachable", "degraded"] = "reachable"
    tags: dict[str, str] = Field(default_factory=dict)


class DeviceInfo(NetworkModel):
    hostname: str
    vendor: str
    platform: str
    model: str
    firmware_version: str
    uptime: str | None = None


class DeviceStatus(NetworkModel):
    hostname: str
    cpu_usage: float | None = None
    memory_usage: float | None = None
    temperature: float | None = None
    fan_status: str | None = None
    power_status: str | None = None
    alarm_count: int | None = None
    alarm_severity: str | None = None  # "normal", "warning", "critical"
    uptime: str | None = None
