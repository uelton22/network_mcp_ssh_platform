from __future__ import annotations

from datetime import datetime

import pytest

from src.models.device import Device
from src.models.topology import Link, NetworkTopology


def _make_device(device_id: str, hostname: str) -> dict:
    return {
        "id": device_id,
        "hostname": hostname,
        "vendor": "huawei",
        "platform": "NE40E",
        "model": "NE40E-X8",
        "firmware_version": "V800R021C10",
        "serial_number": f"SN-{device_id}",
        "management_ip": f"10.0.0.{device_id[-1]}",
    }


def _make_link(
    link_id: str,
    src_dev: str,
    src_iface: str,
    tgt_dev: str,
    tgt_iface: str,
) -> dict:
    return {
        "id": link_id,
        "source_device": src_dev,
        "source_interface": src_iface,
        "target_device": tgt_dev,
        "target_interface": tgt_iface,
        "link_type": "physical",
        "status": "up",
        "discovered_via": "lldp",
    }


def _build_topology() -> NetworkTopology:
    """
    Topology: A -- B -- C -- D
    A is connected to B, B to C, C to D.
    """
    devices = [
        _make_device("A", "PE-A"),
        _make_device("B", "P-B"),
        _make_device("C", "P-C"),
        _make_device("D", "PE-D"),
    ]
    links = [
        _make_link("link-AB", "A", "GE0/0/1", "B", "GE0/0/1"),
        _make_link("link-BC", "B", "GE0/0/2", "C", "GE0/0/1"),
        _make_link("link-CD", "C", "GE0/0/2", "D", "GE0/0/1"),
    ]
    return NetworkTopology(
        devices=devices,
        links=links,
        updated_at=datetime(2026, 3, 6),
    )


class TestLink:
    def test_create_link(self):
        link = Link(
            id="link-01",
            source_device="router-01",
            source_interface="GE0/0/1",
            target_device="router-02",
            target_interface="GE0/0/1",
            link_type="physical",
            status="up",
            discovered_via="lldp",
        )
        assert link.id == "link-01"
        assert link.source_device == "router-01"
        assert link.target_device == "router-02"
        assert link.status == "up"

    @pytest.mark.parametrize("link_type", ["physical", "lag", "logical"])
    def test_valid_link_types(self, link_type: str):
        link = Link(
            id="link-01",
            source_device="r1",
            source_interface="ge1",
            target_device="r2",
            target_interface="ge1",
            link_type=link_type,
            status="up",
            discovered_via="lldp",
        )
        assert link.link_type == link_type

    @pytest.mark.parametrize("discovered", ["lldp", "manual", "cdp"])
    def test_valid_discovered_via(self, discovered: str):
        link = Link(
            id="link-01",
            source_device="r1",
            source_interface="ge1",
            target_device="r2",
            target_interface="ge1",
            link_type="physical",
            status="up",
            discovered_via=discovered,
        )
        assert link.discovered_via == discovered

    def test_speed_optional(self):
        link = Link(
            id="link-01",
            source_device="r1",
            source_interface="ge1",
            target_device="r2",
            target_interface="ge1",
            link_type="physical",
            status="up",
            discovered_via="lldp",
        )
        assert link.speed is None

    def test_link_with_speed(self):
        link = Link(
            id="link-01",
            source_device="r1",
            source_interface="ge1",
            target_device="r2",
            target_interface="ge1",
            link_type="physical",
            speed=10000,
            status="up",
            discovered_via="lldp",
        )
        assert link.speed == 10000


class TestNetworkTopology:
    def test_create_topology(self):
        topo = _build_topology()
        assert len(topo.devices) == 4
        assert len(topo.links) == 3
        assert topo.updated_at == datetime(2026, 3, 6)

    def test_devices_are_device_instances(self):
        topo = _build_topology()
        for device in topo.devices:
            assert isinstance(device, Device)

    def test_links_are_link_instances(self):
        topo = _build_topology()
        for link in topo.links:
            assert isinstance(link, Link)

    def test_empty_topology(self):
        topo = NetworkTopology(updated_at=datetime(2026, 3, 6))
        assert topo.devices == []
        assert topo.links == []

    def test_get_neighbors_returns_correct_neighbors(self):
        topo = _build_topology()
        neighbors_b = topo.get_neighbors("B")
        assert sorted(neighbors_b) == ["A", "C"]

    def test_get_neighbors_leaf_device(self):
        topo = _build_topology()
        neighbors_a = topo.get_neighbors("A")
        assert neighbors_a == ["B"]

    def test_get_neighbors_other_leaf(self):
        topo = _build_topology()
        neighbors_d = topo.get_neighbors("D")
        assert neighbors_d == ["C"]

    def test_get_neighbors_nonexistent_device(self):
        topo = _build_topology()
        assert topo.get_neighbors("Z") == []

    def test_get_path_adjacent(self):
        topo = _build_topology()
        path = topo.get_path("A", "B")
        assert path == ["A", "B"]

    def test_get_path_multi_hop(self):
        topo = _build_topology()
        path = topo.get_path("A", "D")
        assert path == ["A", "B", "C", "D"]

    def test_get_path_same_device(self):
        topo = _build_topology()
        path = topo.get_path("A", "A")
        assert path == ["A"]

    def test_get_path_reverse(self):
        topo = _build_topology()
        path = topo.get_path("D", "A")
        assert path == ["D", "C", "B", "A"]

    def test_get_path_unreachable(self):
        devices = [_make_device("X", "Isolated")]
        topo = NetworkTopology(
            devices=[*_build_topology().devices, Device(**devices[0])],
            links=_build_topology().links,
            updated_at=datetime(2026, 3, 6),
        )
        path = topo.get_path("A", "X")
        assert path == []

    def test_get_connected_component_full(self):
        topo = _build_topology()
        component = topo.get_connected_component("A")
        assert component == ["A", "B", "C", "D"]

    def test_get_connected_component_from_middle(self):
        topo = _build_topology()
        component = topo.get_connected_component("B")
        assert component == ["A", "B", "C", "D"]

    def test_get_connected_component_isolated(self):
        isolated_dev = Device(**_make_device("X", "Isolated"))
        topo = NetworkTopology(
            devices=[*_build_topology().devices, isolated_dev],
            links=_build_topology().links,
            updated_at=datetime(2026, 3, 6),
        )
        component = topo.get_connected_component("X")
        assert component == ["X"]

    def test_get_connected_component_nonexistent(self):
        topo = _build_topology()
        assert topo.get_connected_component("Z") == []

    def test_model_dump(self):
        topo = _build_topology()
        dumped = topo.model_dump()
        assert len(dumped["devices"]) == 4
        assert len(dumped["links"]) == 3
        assert isinstance(dumped["devices"][0], dict)
