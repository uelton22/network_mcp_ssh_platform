from __future__ import annotations

import pytest
from pydantic import ValidationError

from src.models.bgp import BGPInstance, BGPPeer, BGPRoute


def _valid_peer_data() -> dict:
    return {
        "device_id": "router-01",
        "peer_address": "10.0.0.2",
        "remote_as": 65001,
        "state": "Established",
    }


class TestBGPPeer:
    def test_create_peer(self):
        peer = BGPPeer(**_valid_peer_data())
        assert peer.device_id == "router-01"
        assert peer.peer_address == "10.0.0.2"
        assert peer.remote_as == 65001
        assert peer.state == "Established"

    def test_default_address_family(self):
        peer = BGPPeer(**_valid_peer_data())
        assert peer.address_family == "ipv4-unicast"

    def test_default_is_route_reflector_client_false(self):
        peer = BGPPeer(**_valid_peer_data())
        assert peer.is_route_reflector_client is False

    def test_optional_fields_default_none(self):
        peer = BGPPeer(**_valid_peer_data())
        assert peer.uptime is None
        assert peer.prefixes_received is None
        assert peer.prefixes_sent is None
        assert peer.description is None
        assert peer.update_source is None

    def test_peer_with_all_fields(self):
        data = {
            **_valid_peer_data(),
            "uptime": "5d 12:30:00",
            "prefixes_received": 150000,
            "prefixes_sent": 80000,
            "address_family": "vpnv4-unicast",
            "description": "iBGP to PE-02",
            "is_route_reflector_client": True,
            "update_source": "LoopBack0",
        }
        peer = BGPPeer(**data)
        assert peer.prefixes_received == 150000
        assert peer.is_route_reflector_client is True
        assert peer.address_family == "vpnv4-unicast"

    @pytest.mark.parametrize(
        "state",
        ["Idle", "Connect", "Active", "OpenSent", "OpenConfirm", "Established"],
    )
    def test_various_peer_states(self, state: str):
        data = {**_valid_peer_data(), "state": state}
        peer = BGPPeer(**data)
        assert peer.state == state

    def test_missing_remote_as_raises(self):
        data = _valid_peer_data()
        del data["remote_as"]
        with pytest.raises(ValidationError):
            BGPPeer(**data)


class TestBGPRoute:
    def test_create_route(self):
        route = BGPRoute(prefix="10.1.0.0/24", next_hop="10.0.0.2")
        assert route.prefix == "10.1.0.0/24"
        assert route.next_hop == "10.0.0.2"

    def test_default_community_empty(self):
        route = BGPRoute(prefix="10.1.0.0/24", next_hop="10.0.0.2")
        assert route.community == []

    def test_default_best_false(self):
        route = BGPRoute(prefix="10.1.0.0/24", next_hop="10.0.0.2")
        assert route.best is False

    def test_route_with_community_list(self):
        route = BGPRoute(
            prefix="10.1.0.0/24",
            next_hop="10.0.0.2",
            community=["65000:100", "65000:200", "no-export"],
        )
        assert len(route.community) == 3
        assert "no-export" in route.community

    def test_route_with_all_fields(self):
        route = BGPRoute(
            prefix="10.1.0.0/24",
            next_hop="10.0.0.2",
            local_preference=200,
            med=50,
            as_path="65001 65002 65003",
            origin="igp",
            community=["65000:100"],
            best=True,
            status="*>",
        )
        assert route.local_preference == 200
        assert route.med == 50
        assert route.as_path == "65001 65002 65003"
        assert route.best is True

    def test_optional_fields_default_none(self):
        route = BGPRoute(prefix="10.1.0.0/24", next_hop="10.0.0.2")
        assert route.local_preference is None
        assert route.med is None
        assert route.as_path is None
        assert route.origin is None
        assert route.status is None


class TestBGPInstance:
    def test_create_instance(self):
        instance = BGPInstance(
            device_id="router-01",
            local_as=65000,
            router_id="10.0.0.1",
        )
        assert instance.device_id == "router-01"
        assert instance.local_as == 65000
        assert instance.router_id == "10.0.0.1"

    def test_default_peers_empty(self):
        instance = BGPInstance(
            device_id="router-01",
            local_as=65000,
            router_id="10.0.0.1",
        )
        assert instance.peers == []

    def test_instance_with_nested_peers(self):
        instance = BGPInstance(
            device_id="router-01",
            local_as=65000,
            router_id="10.0.0.1",
            peers=[
                _valid_peer_data(),
                {
                    "device_id": "router-01",
                    "peer_address": "10.0.0.3",
                    "remote_as": 65002,
                    "state": "Idle",
                },
            ],
        )
        assert len(instance.peers) == 2
        assert isinstance(instance.peers[0], BGPPeer)
        assert instance.peers[0].state == "Established"
        assert instance.peers[1].state == "Idle"

    def test_model_dump_nested(self):
        instance = BGPInstance(
            device_id="router-01",
            local_as=65000,
            router_id="10.0.0.1",
            peers=[_valid_peer_data()],
        )
        dumped = instance.model_dump()
        assert dumped["local_as"] == 65000
        assert len(dumped["peers"]) == 1
        assert dumped["peers"][0]["peer_address"] == "10.0.0.2"

    def test_missing_local_as_raises(self):
        with pytest.raises(ValidationError):
            BGPInstance(device_id="router-01", router_id="10.0.0.1")
