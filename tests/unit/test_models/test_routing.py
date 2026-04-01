from __future__ import annotations

import pytest
from pydantic import ValidationError

from src.models.routing import OSPFArea, OSPFNeighbor, OSPFProcess, Route


def _valid_route_data() -> dict:
    return {
        "device_id": "router-01",
        "destination": "10.1.0.0/24",
        "next_hop": "10.0.0.2",
        "protocol": "ospf",
    }


class TestRoute:
    def test_create_route(self):
        route = Route(**_valid_route_data())
        assert route.device_id == "router-01"
        assert route.destination == "10.1.0.0/24"
        assert route.next_hop == "10.0.0.2"
        assert route.protocol == "ospf"

    def test_default_vrf(self):
        route = Route(**_valid_route_data())
        assert route.vrf == "default"

    def test_default_active_true(self):
        route = Route(**_valid_route_data())
        assert route.active is True

    def test_custom_vrf(self):
        data = {**_valid_route_data(), "vrf": "VPN_CUSTOMER_A"}
        route = Route(**data)
        assert route.vrf == "VPN_CUSTOMER_A"

    @pytest.mark.parametrize(
        "protocol",
        ["connected", "static", "ospf", "bgp", "isis", "rip"],
    )
    def test_valid_protocols(self, protocol: str):
        data = {**_valid_route_data(), "protocol": protocol}
        route = Route(**data)
        assert route.protocol == protocol

    def test_invalid_protocol_raises(self):
        data = {**_valid_route_data(), "protocol": "eigrp"}
        with pytest.raises(ValidationError):
            Route(**data)

    def test_optional_fields_default_none(self):
        route = Route(**_valid_route_data())
        assert route.preference is None
        assert route.metric is None
        assert route.interface is None
        assert route.age is None

    def test_full_route(self):
        data = {
            **_valid_route_data(),
            "preference": 10,
            "metric": 200,
            "interface": "GE0/0/1",
            "vrf": "VPN_A",
            "age": "00:15:32",
            "active": False,
        }
        route = Route(**data)
        assert route.preference == 10
        assert route.metric == 200
        assert route.active is False

    def test_model_dump(self):
        route = Route(**_valid_route_data())
        dumped = route.model_dump()
        assert dumped["vrf"] == "default"
        assert dumped["active"] is True


class TestOSPFNeighbor:
    def _valid_data(self) -> dict:
        return {
            "device_id": "router-01",
            "neighbor_router_id": "10.0.0.2",
            "neighbor_address": "10.0.0.2",
            "state": "Full",
            "priority": 1,
            "interface": "GE0/0/1",
        }

    def test_create_neighbor(self):
        neighbor = OSPFNeighbor(**self._valid_data())
        assert neighbor.neighbor_router_id == "10.0.0.2"
        assert neighbor.state == "Full"
        assert neighbor.priority == 1

    def test_optional_area_id(self):
        neighbor = OSPFNeighbor(**self._valid_data())
        assert neighbor.area_id is None

    def test_with_area_and_dead_timer(self):
        data = {
            **self._valid_data(),
            "area_id": "0.0.0.0",
            "dead_timer": "00:00:37",
        }
        neighbor = OSPFNeighbor(**data)
        assert neighbor.area_id == "0.0.0.0"
        assert neighbor.dead_timer == "00:00:37"

    def test_missing_priority_raises(self):
        data = self._valid_data()
        del data["priority"]
        with pytest.raises(ValidationError):
            OSPFNeighbor(**data)


class TestOSPFArea:
    def test_create_area(self):
        area = OSPFArea(area_id="0.0.0.0", area_type="backbone")
        assert area.area_id == "0.0.0.0"
        assert area.area_type == "backbone"

    def test_default_interfaces_empty(self):
        area = OSPFArea(area_id="0.0.0.1", area_type="normal")
        assert area.interfaces == []

    @pytest.mark.parametrize("area_type", ["normal", "stub", "nssa", "backbone"])
    def test_valid_area_types(self, area_type: str):
        area = OSPFArea(area_id="0.0.0.0", area_type=area_type)
        assert area.area_type == area_type

    def test_invalid_area_type_raises(self):
        with pytest.raises(ValidationError):
            OSPFArea(area_id="0.0.0.0", area_type="totally-stubby")

    def test_area_with_interfaces(self):
        area = OSPFArea(
            area_id="0.0.0.0",
            area_type="backbone",
            interfaces=["GE0/0/1", "GE0/0/2", "LoopBack0"],
        )
        assert len(area.interfaces) == 3


class TestOSPFProcess:
    def test_create_process(self):
        process = OSPFProcess(
            device_id="router-01",
            process_id=1,
            router_id="10.0.0.1",
        )
        assert process.device_id == "router-01"
        assert process.process_id == 1
        assert process.router_id == "10.0.0.1"

    def test_default_areas_empty(self):
        process = OSPFProcess(
            device_id="router-01",
            process_id=1,
            router_id="10.0.0.1",
        )
        assert process.areas == []

    def test_default_neighbors_empty(self):
        process = OSPFProcess(
            device_id="router-01",
            process_id=1,
            router_id="10.0.0.1",
        )
        assert process.neighbors == []

    def test_process_with_nested_areas_and_neighbors(self):
        process = OSPFProcess(
            device_id="router-01",
            process_id=1,
            router_id="10.0.0.1",
            areas=[
                {
                    "area_id": "0.0.0.0",
                    "area_type": "backbone",
                    "interfaces": ["GE0/0/1", "LoopBack0"],
                },
                {
                    "area_id": "0.0.0.1",
                    "area_type": "nssa",
                    "interfaces": ["GE0/0/2"],
                },
            ],
            neighbors=[
                {
                    "device_id": "router-01",
                    "neighbor_router_id": "10.0.0.2",
                    "neighbor_address": "10.0.0.2",
                    "state": "Full",
                    "priority": 1,
                    "interface": "GE0/0/1",
                    "area_id": "0.0.0.0",
                },
            ],
        )
        assert len(process.areas) == 2
        assert isinstance(process.areas[0], OSPFArea)
        assert len(process.neighbors) == 1
        assert isinstance(process.neighbors[0], OSPFNeighbor)
        assert process.neighbors[0].state == "Full"

    def test_model_dump_nested(self):
        process = OSPFProcess(
            device_id="router-01",
            process_id=1,
            router_id="10.0.0.1",
            areas=[{"area_id": "0.0.0.0", "area_type": "backbone"}],
        )
        dumped = process.model_dump()
        assert dumped["areas"][0]["area_id"] == "0.0.0.0"
