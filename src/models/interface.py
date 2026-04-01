from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import Field

from src.models.base import NetworkModel


class Interface(NetworkModel):
    device_id: str
    name: str
    vendor_name: str
    type: Literal["physical", "virtual", "loopback", "lag", "vlanif", "tunnel", "mgmt"]
    admin_status: Literal["up", "down"]
    oper_status: Literal["up", "down", "testing"]
    speed: int | None = None
    duplex: Literal["full", "half", "auto"] | None = None
    mtu: int | None = None
    description: str | None = None
    mac_address: str | None = None
    ipv4_address: str | None = None
    ipv4_mask: str | None = None
    ipv6_addresses: list[str] = Field(default_factory=list)
    vlan_id: int | None = None
    lag_parent: str | None = None
    snmp_index: int | None = None
    last_status_change: datetime | None = None
    # Subinterface fields
    is_subinterface: bool = False
    parent_interface: str | None = None
    # Real-time utilization from brief output (e.g. Huawei display interface brief)
    in_utilization_percent: float | None = None
    out_utilization_percent: float | None = None


class InterfaceDetail(Interface):
    bandwidth: int | None = None
    last_clear: str | None = None
    media_type: str | None = None


class InterfaceCounters(NetworkModel):
    device_id: str
    interface_name: str
    in_octets: int = 0
    out_octets: int = 0
    in_packets: int = 0
    out_packets: int = 0
    in_errors: int = 0
    out_errors: int = 0
    in_discards: int = 0
    out_discards: int = 0
    in_broadcast: int = 0
    out_broadcast: int = 0
    in_multicast: int = 0
    out_multicast: int = 0
    in_utilization_percent: float | None = None
    out_utilization_percent: float | None = None
    collected_at: datetime


class InterfaceUtilization(NetworkModel):
    """Layer 1/2 bandwidth utilization — Datacom: show interface utilization."""

    device_id: str
    interface_name: str
    l1_rx_bps: float = 0.0
    l1_tx_bps: float = 0.0
    l2_rx_bps: float = 0.0
    l2_tx_bps: float = 0.0
    collected_at: datetime
