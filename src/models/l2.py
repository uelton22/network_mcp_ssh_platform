from __future__ import annotations

from typing import Literal

from pydantic import Field

from src.models.base import NetworkModel


class MACEntry(NetworkModel):
    device_id: str
    mac_address: str
    vlan_id: int
    interface: str
    entry_type: Literal["dynamic", "static", "blackhole"]


class ARPEntry(NetworkModel):
    device_id: str
    ip_address: str
    mac_address: str
    interface: str
    vrf: str = "default"
    entry_type: Literal["dynamic", "static", "local"]
    age: str | None = None


class VLAN(NetworkModel):
    device_id: str
    vlan_id: int
    name: str | None = None
    description: str | None = None
    tagged_interfaces: list[str] = Field(default_factory=list)
    untagged_interfaces: list[str] = Field(default_factory=list)
    status: Literal["active", "suspended"] = "active"
