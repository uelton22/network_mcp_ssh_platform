from __future__ import annotations

from typing import Literal

from pydantic import Field

from src.models.base import NetworkModel


class Route(NetworkModel):
    device_id: str
    destination: str
    next_hop: str
    protocol: Literal["connected", "static", "ospf", "bgp", "isis", "rip"]
    preference: int | None = None
    metric: int | None = None
    interface: str | None = None
    vrf: str = "default"
    age: str | None = None
    active: bool = True


class OSPFNeighbor(NetworkModel):
    device_id: str
    neighbor_router_id: str
    neighbor_address: str
    state: str
    priority: int
    interface: str
    area_id: str | None = None
    dead_timer: str | None = None
    # Extended fields
    uptime: str | None = None
    bfd_status: str | None = None
    dr_address: str | None = None
    bdr_address: str | None = None


class OSPFArea(NetworkModel):
    area_id: str
    area_type: Literal["normal", "stub", "nssa", "backbone"]
    interfaces: list[str] = Field(default_factory=list)


class OSPFProcess(NetworkModel):
    device_id: str
    process_id: int
    router_id: str
    areas: list[OSPFArea] = Field(default_factory=list)
    neighbors: list[OSPFNeighbor] = Field(default_factory=list)
