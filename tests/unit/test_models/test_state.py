from __future__ import annotations

from datetime import datetime

import pytest
from pydantic import ValidationError

from src.models.bgp import BGPInstance
from src.models.device import Device
from src.models.interface import Interface, InterfaceCounters
from src.models.lag import LAG, LAGMember
from src.models.routing import OSPFProcess, Route
from src.models.services import VPLSService
from src.models.state import DeviceState


def _device_data() -> dict:
    return {
        "id": "router-01",
        "hostname": "PE-CORE-01",
        "vendor": "huawei",
        "platform": "NE40E",
        "model": "NE40E-X8",
        "firmware_version": "V800R021C10",
        "serial_number": "2102350BYN10KB000042",
        "management_ip": "10.0.0.1",
    }


def _interface_data() -> dict:
    return {
        "device_id": "router-01",
        "name": "GE0/0/1",
        "vendor_name": "GigabitEthernet0/0/1",
        "type": "physical",
        "admin_status": "up",
        "oper_status": "up",
    }


class TestDeviceState:
    def test_create_minimal_state(self):
        state = DeviceState(
            device=_device_data(),
            collected_at=datetime(2026, 3, 6, 12, 0),
        )
        assert isinstance(state.device, Device)
        assert state.device.hostname == "PE-CORE-01"
        assert state.collected_at == datetime(2026, 3, 6, 12, 0)

    def test_empty_lists_by_default(self):
        state = DeviceState(
            device=_device_data(),
            collected_at=datetime(2026, 3, 6),
        )
        assert state.interfaces == []
        assert state.interface_counters == []
        assert state.lags == []
        assert state.routes == []
        assert state.vpls_services == []
        assert state.vpws_services == []
        assert state.vpn_instances == []
        assert state.lldp_neighbors == []
        assert state.arp_entries == []
        assert state.mac_entries == []
        assert state.vlans == []
        assert state.ldp_sessions == []
        assert state.mpls_lsp == []

    def test_optional_fields_default_none(self):
        state = DeviceState(
            device=_device_data(),
            collected_at=datetime(2026, 3, 6),
        )
        assert state.ospf is None
        assert state.bgp is None
        assert state.mpls is None
        assert state.running_config is None

    def test_state_with_interfaces(self):
        state = DeviceState(
            device=_device_data(),
            interfaces=[
                _interface_data(),
                {
                    **_interface_data(),
                    "name": "GE0/0/2",
                    "vendor_name": "GigabitEthernet0/0/2",
                },
            ],
            collected_at=datetime(2026, 3, 6),
        )
        assert len(state.interfaces) == 2
        assert isinstance(state.interfaces[0], Interface)

    def test_state_with_counters(self):
        state = DeviceState(
            device=_device_data(),
            interface_counters=[
                {
                    "device_id": "router-01",
                    "interface_name": "GE0/0/1",
                    "in_octets": 1000000,
                    "out_octets": 2000000,
                    "collected_at": datetime(2026, 3, 6, 12, 0),
                },
            ],
            collected_at=datetime(2026, 3, 6),
        )
        assert len(state.interface_counters) == 1
        assert isinstance(state.interface_counters[0], InterfaceCounters)
        assert state.interface_counters[0].in_octets == 1000000

    def test_state_with_lags(self):
        state = DeviceState(
            device=_device_data(),
            lags=[
                {
                    "device_id": "router-01",
                    "lag_id": "1",
                    "name": "Eth-Trunk1",
                    "mode": "lacp",
                    "admin_status": "up",
                    "oper_status": "up",
                    "members": [
                        {
                            "interface_name": "GE0/0/1",
                            "oper_status": "up",
                            "aggregation_status": "active",
                        },
                    ],
                },
            ],
            collected_at=datetime(2026, 3, 6),
        )
        assert len(state.lags) == 1
        assert isinstance(state.lags[0], LAG)
        assert len(state.lags[0].members) == 1
        assert isinstance(state.lags[0].members[0], LAGMember)

    def test_state_with_ospf(self):
        state = DeviceState(
            device=_device_data(),
            ospf={
                "device_id": "router-01",
                "process_id": 1,
                "router_id": "10.0.0.1",
                "areas": [
                    {"area_id": "0.0.0.0", "area_type": "backbone"},
                ],
                "neighbors": [
                    {
                        "device_id": "router-01",
                        "neighbor_router_id": "10.0.0.2",
                        "neighbor_address": "10.0.0.2",
                        "state": "Full",
                        "priority": 1,
                        "interface": "GE0/0/1",
                    },
                ],
            },
            collected_at=datetime(2026, 3, 6),
        )
        assert isinstance(state.ospf, OSPFProcess)
        assert state.ospf.process_id == 1
        assert len(state.ospf.neighbors) == 1

    def test_state_with_bgp(self):
        state = DeviceState(
            device=_device_data(),
            bgp={
                "device_id": "router-01",
                "local_as": 65000,
                "router_id": "10.0.0.1",
                "peers": [
                    {
                        "device_id": "router-01",
                        "peer_address": "10.0.0.2",
                        "remote_as": 65001,
                        "state": "Established",
                    },
                ],
            },
            collected_at=datetime(2026, 3, 6),
        )
        assert isinstance(state.bgp, BGPInstance)
        assert state.bgp.local_as == 65000

    def test_state_with_routes(self):
        state = DeviceState(
            device=_device_data(),
            routes=[
                {
                    "device_id": "router-01",
                    "destination": "10.1.0.0/24",
                    "next_hop": "10.0.0.2",
                    "protocol": "ospf",
                },
                {
                    "device_id": "router-01",
                    "destination": "0.0.0.0/0",
                    "next_hop": "10.0.0.254",
                    "protocol": "static",
                },
            ],
            collected_at=datetime(2026, 3, 6),
        )
        assert len(state.routes) == 2
        assert isinstance(state.routes[0], Route)

    def test_state_with_vpls_services(self):
        state = DeviceState(
            device=_device_data(),
            vpls_services=[
                {
                    "device_id": "router-01",
                    "service_name": "VPLS-100",
                    "signaling": "ldp",
                    "admin_status": "up",
                    "oper_status": "up",
                },
            ],
            collected_at=datetime(2026, 3, 6),
        )
        assert len(state.vpls_services) == 1
        assert isinstance(state.vpls_services[0], VPLSService)

    def test_state_with_running_config(self):
        state = DeviceState(
            device=_device_data(),
            running_config="sysname PE-CORE-01\n#\ninterface GE0/0/1\n",
            collected_at=datetime(2026, 3, 6),
        )
        assert "sysname" in state.running_config

    def test_missing_device_raises(self):
        with pytest.raises(ValidationError):
            DeviceState(collected_at=datetime(2026, 3, 6))

    def test_missing_collected_at_raises(self):
        with pytest.raises(ValidationError):
            DeviceState(device=_device_data())

    def test_serialization_full_state(self):
        state = DeviceState(
            device=_device_data(),
            interfaces=[_interface_data()],
            routes=[
                {
                    "device_id": "router-01",
                    "destination": "10.1.0.0/24",
                    "next_hop": "10.0.0.2",
                    "protocol": "ospf",
                },
            ],
            ospf={
                "device_id": "router-01",
                "process_id": 1,
                "router_id": "10.0.0.1",
            },
            collected_at=datetime(2026, 3, 6),
        )
        dumped = state.model_dump()
        assert isinstance(dumped, dict)
        assert dumped["device"]["hostname"] == "PE-CORE-01"
        assert len(dumped["interfaces"]) == 1
        assert len(dumped["routes"]) == 1
        assert dumped["ospf"]["process_id"] == 1
        assert dumped["bgp"] is None

    def test_serialization_json(self):
        state = DeviceState(
            device=_device_data(),
            collected_at=datetime(2026, 3, 6),
        )
        json_str = state.model_dump_json()
        assert "PE-CORE-01" in json_str
        assert "router-01" in json_str
