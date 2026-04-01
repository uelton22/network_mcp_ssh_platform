from __future__ import annotations

from datetime import datetime

from pydantic import Field

from src.models.base import NetworkModel
from src.models.bgp import BGPInstance
from src.models.device import Device
from src.models.interface import Interface, InterfaceCounters, InterfaceUtilization
from src.models.inventory import DeviceInventory
from src.models.l2 import VLAN, ARPEntry, MACEntry
from src.models.lag import LAG
from src.models.lldp import LLDPNeighbor
from src.models.mpls import LDPSession, MPLSConfig
from src.models.routing import OSPFProcess, Route
from src.models.services import VPLSService, VPNInstance, VPWSService


class DeviceState(NetworkModel):
    device: Device
    interfaces: list[Interface] = Field(default_factory=list)
    interface_counters: list[InterfaceCounters] = Field(default_factory=list)
    interface_utilization: list[InterfaceUtilization] = Field(default_factory=list)
    lags: list[LAG] = Field(default_factory=list)
    ospf: OSPFProcess | None = None
    bgp: BGPInstance | None = None
    mpls: MPLSConfig | None = None
    ldp_sessions: list[LDPSession] = Field(default_factory=list)
    vpls_services: list[VPLSService] = Field(default_factory=list)
    vpws_services: list[VPWSService] = Field(default_factory=list)
    vpn_instances: list[VPNInstance] = Field(default_factory=list)
    lldp_neighbors: list[LLDPNeighbor] = Field(default_factory=list)
    routes: list[Route] = Field(default_factory=list)
    arp_entries: list[ARPEntry] = Field(default_factory=list)
    mac_entries: list[MACEntry] = Field(default_factory=list)
    vlans: list[VLAN] = Field(default_factory=list)
    inventory: DeviceInventory | None = None
    running_config: str | None = None
    collected_at: datetime
