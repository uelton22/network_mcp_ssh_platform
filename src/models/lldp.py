from __future__ import annotations

from pydantic import Field

from src.models.base import NetworkModel


class LLDPNeighbor(NetworkModel):
    device_id: str
    local_interface: str
    remote_device: str
    remote_interface: str
    remote_chassis_id: str | None = None
    remote_management_ip: str | None = None
    remote_system_description: str | None = None
    capabilities: list[str] = Field(default_factory=list)
