from __future__ import annotations

from datetime import datetime

import pytest
from pydantic import ValidationError

from src.models.interface import Interface, InterfaceCounters, InterfaceDetail


def _valid_interface_data() -> dict:
    return {
        "device_id": "router-01",
        "name": "GE0/0/1",
        "vendor_name": "GigabitEthernet0/0/1",
        "type": "physical",
        "admin_status": "up",
        "oper_status": "up",
    }


class TestInterface:
    def test_create_with_required_fields(self):
        iface = Interface(**_valid_interface_data())
        assert iface.device_id == "router-01"
        assert iface.name == "GE0/0/1"
        assert iface.vendor_name == "GigabitEthernet0/0/1"
        assert iface.type == "physical"

    def test_admin_status_up(self):
        iface = Interface(**_valid_interface_data())
        assert iface.admin_status == "up"

    def test_admin_status_down(self):
        data = {**_valid_interface_data(), "admin_status": "down"}
        iface = Interface(**data)
        assert iface.admin_status == "down"

    def test_invalid_admin_status_raises(self):
        data = {**_valid_interface_data(), "admin_status": "disabled"}
        with pytest.raises(ValidationError):
            Interface(**data)

    def test_oper_status_testing(self):
        data = {**_valid_interface_data(), "oper_status": "testing"}
        iface = Interface(**data)
        assert iface.oper_status == "testing"

    def test_invalid_oper_status_raises(self):
        data = {**_valid_interface_data(), "oper_status": "error"}
        with pytest.raises(ValidationError):
            Interface(**data)

    @pytest.mark.parametrize(
        "itype",
        ["physical", "virtual", "loopback", "lag", "vlanif", "tunnel", "mgmt"],
    )
    def test_valid_interface_types(self, itype: str):
        data = {**_valid_interface_data(), "type": itype}
        iface = Interface(**data)
        assert iface.type == itype

    def test_invalid_type_raises(self):
        data = {**_valid_interface_data(), "type": "serial"}
        with pytest.raises(ValidationError):
            Interface(**data)

    def test_speed_as_int_mbps(self):
        data = {**_valid_interface_data(), "speed": 10000}
        iface = Interface(**data)
        assert iface.speed == 10000

    def test_optional_fields_default_none(self):
        iface = Interface(**_valid_interface_data())
        assert iface.speed is None
        assert iface.duplex is None
        assert iface.mtu is None
        assert iface.description is None
        assert iface.mac_address is None
        assert iface.ipv4_address is None
        assert iface.ipv4_mask is None
        assert iface.vlan_id is None
        assert iface.lag_parent is None
        assert iface.snmp_index is None
        assert iface.last_status_change is None

    def test_ipv6_addresses_default_empty(self):
        iface = Interface(**_valid_interface_data())
        assert iface.ipv6_addresses == []

    def test_all_optional_fields(self):
        data = {
            **_valid_interface_data(),
            "speed": 1000,
            "duplex": "full",
            "mtu": 9000,
            "description": "Uplink to P router",
            "mac_address": "aa:bb:cc:dd:ee:ff",
            "ipv4_address": "10.0.0.1",
            "ipv4_mask": "255.255.255.252",
            "ipv6_addresses": ["2001:db8::1/64"],
            "vlan_id": 100,
            "lag_parent": "Eth-Trunk1",
            "snmp_index": 42,
            "last_status_change": datetime(2026, 3, 1),
        }
        iface = Interface(**data)
        assert iface.mtu == 9000
        assert iface.ipv6_addresses == ["2001:db8::1/64"]
        assert iface.lag_parent == "Eth-Trunk1"

    @pytest.mark.parametrize("duplex", ["full", "half", "auto"])
    def test_valid_duplex_values(self, duplex: str):
        data = {**_valid_interface_data(), "duplex": duplex}
        iface = Interface(**data)
        assert iface.duplex == duplex

    def test_invalid_duplex_raises(self):
        data = {**_valid_interface_data(), "duplex": "unknown"}
        with pytest.raises(ValidationError):
            Interface(**data)

    def test_model_dump(self):
        iface = Interface(**_valid_interface_data())
        dumped = iface.model_dump()
        assert isinstance(dumped, dict)
        assert dumped["name"] == "GE0/0/1"
        assert dumped["ipv6_addresses"] == []


class TestInterfaceDetail:
    def test_extends_interface(self):
        data = {
            **_valid_interface_data(),
            "bandwidth": 10000,
            "last_clear": "2026-01-01",
            "media_type": "fiber",
        }
        detail = InterfaceDetail(**data)
        assert detail.name == "GE0/0/1"
        assert detail.bandwidth == 10000
        assert detail.media_type == "fiber"

    def test_extra_fields_default_none(self):
        detail = InterfaceDetail(**_valid_interface_data())
        assert detail.bandwidth is None
        assert detail.last_clear is None
        assert detail.media_type is None

    def test_is_subclass_of_interface(self):
        assert issubclass(InterfaceDetail, Interface)


class TestInterfaceCounters:
    def _valid_counters_data(self) -> dict:
        return {
            "device_id": "router-01",
            "interface_name": "GE0/0/1",
            "collected_at": datetime(2026, 3, 6, 12, 0),
        }

    def test_create_with_required_fields(self):
        counters = InterfaceCounters(**self._valid_counters_data())
        assert counters.device_id == "router-01"
        assert counters.interface_name == "GE0/0/1"
        assert counters.collected_at == datetime(2026, 3, 6, 12, 0)

    def test_default_values_are_zero(self):
        counters = InterfaceCounters(**self._valid_counters_data())
        assert counters.in_octets == 0
        assert counters.out_octets == 0
        assert counters.in_packets == 0
        assert counters.out_packets == 0
        assert counters.in_errors == 0
        assert counters.out_errors == 0
        assert counters.in_discards == 0
        assert counters.out_discards == 0
        assert counters.in_broadcast == 0
        assert counters.out_broadcast == 0
        assert counters.in_multicast == 0
        assert counters.out_multicast == 0

    def test_utilization_defaults_none(self):
        counters = InterfaceCounters(**self._valid_counters_data())
        assert counters.in_utilization_percent is None
        assert counters.out_utilization_percent is None

    def test_with_traffic_values(self):
        data = {
            **self._valid_counters_data(),
            "in_octets": 1_500_000_000,
            "out_octets": 2_300_000_000,
            "in_packets": 1_200_000,
            "out_packets": 1_800_000,
            "in_errors": 12,
            "out_errors": 3,
            "in_utilization_percent": 45.7,
            "out_utilization_percent": 68.2,
        }
        counters = InterfaceCounters(**data)
        assert counters.in_octets == 1_500_000_000
        assert counters.in_utilization_percent == 45.7

    def test_missing_collected_at_raises(self):
        with pytest.raises(ValidationError):
            InterfaceCounters(device_id="router-01", interface_name="GE0/0/1")

    def test_collected_at_accepts_datetime(self):
        now = datetime.now()
        data = {**self._valid_counters_data(), "collected_at": now}
        counters = InterfaceCounters(**data)
        assert counters.collected_at == now
