from __future__ import annotations

from typing import Literal

from pydantic import Field

from src.models.base import NetworkModel


class VPLSPeer(NetworkModel):
    peer_address: str
    pw_id: int
    pw_state: str
    pw_type: str | None = None


class VPLSService(NetworkModel):
    device_id: str
    service_name: str
    service_id: str | None = None
    signaling: Literal["ldp", "bgp"]
    mtu: int | None = None
    encapsulation: Literal["ethernet", "vlan"] | None = None
    admin_status: Literal["up", "down"]
    oper_status: Literal["up", "down"]
    peers: list[VPLSPeer] = Field(default_factory=list)
    access_interfaces: list[str] = Field(default_factory=list)
    bridge_domain_id: int | None = None


class VPWSService(NetworkModel):
    device_id: str
    service_name: str
    peer_address: str
    pw_id: int
    pw_type: Literal["ethernet", "vlan"]
    admin_status: Literal["up", "down"]
    oper_status: Literal["up", "down"]
    access_interface: str
    encapsulation: str | None = None
    vlan_id: int | None = None


class VPNInstance(NetworkModel):
    device_id: str
    name: str
    route_distinguisher: str
    import_targets: list[str] = Field(default_factory=list)
    export_targets: list[str] = Field(default_factory=list)
    interfaces: list[str] = Field(default_factory=list)
    address_families: list[str] = Field(default_factory=list)
    route_count: int | None = None


class ServiceEndpoint(NetworkModel):
    device_id: str
    interface: str
    vlan_id: int | None = None
    ip_address: str | None = None
    role: Literal["pe", "ce", "p"]


class NetworkService(NetworkModel):
    id: str
    name: str
    service_type: Literal["vpls", "vpws", "l3vpn", "internet", "p2p"]
    endpoints: list[ServiceEndpoint] = Field(default_factory=list)
    status: Literal["active", "degraded", "down"]
