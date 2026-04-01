from __future__ import annotations

from src.models.base import NetworkModel
from src.models.bgp import BGPInstance, BGPPeer, BGPRoute
from src.models.device import Device, DeviceInfo, DeviceStatus
from src.models.interface import Interface, InterfaceCounters, InterfaceDetail
from src.models.inventory import DeviceInventory, InventoryModule
from src.models.l2 import VLAN, ARPEntry, MACEntry
from src.models.lag import LAG, LAGMember
from src.models.lldp import LLDPNeighbor
from src.models.mpls import MPLSLSP, LDPSession, MPLSConfig
from src.models.routing import OSPFArea, OSPFNeighbor, OSPFProcess, Route
from src.models.services import (
    NetworkService,
    ServiceEndpoint,
    VPLSPeer,
    VPLSService,
    VPNInstance,
    VPWSService,
)
from src.models.state import DeviceState
from src.models.topology import Link, NetworkTopology

__all__ = [
    "LAG",
    "MPLSLSP",
    "VLAN",
    "ARPEntry",
    "BGPInstance",
    "BGPPeer",
    "BGPRoute",
    "Device",
    "DeviceInfo",
    "DeviceInventory",
    "DeviceState",
    "DeviceStatus",
    "Interface",
    "InterfaceCounters",
    "InterfaceDetail",
    "InventoryModule",
    "LAGMember",
    "LDPSession",
    "LLDPNeighbor",
    "Link",
    "MACEntry",
    "MPLSConfig",
    "NetworkModel",
    "NetworkService",
    "NetworkTopology",
    "OSPFArea",
    "OSPFNeighbor",
    "OSPFProcess",
    "Route",
    "ServiceEndpoint",
    "VPLSPeer",
    "VPLSService",
    "VPNInstance",
    "VPWSService",
]
