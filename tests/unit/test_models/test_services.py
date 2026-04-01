from __future__ import annotations

import pytest
from pydantic import ValidationError

from src.models.services import (
    NetworkService,
    ServiceEndpoint,
    VPLSPeer,
    VPLSService,
    VPNInstance,
    VPWSService,
)


def _valid_vpls_data() -> dict:
    return {
        "device_id": "router-01",
        "service_name": "VPLS-CUSTOMER-A",
        "signaling": "ldp",
        "admin_status": "up",
        "oper_status": "up",
    }


class TestVPLSPeer:
    def test_create_peer(self):
        peer = VPLSPeer(
            peer_address="10.0.0.2",
            pw_id=100,
            pw_state="up",
        )
        assert peer.peer_address == "10.0.0.2"
        assert peer.pw_id == 100
        assert peer.pw_state == "up"

    def test_pw_type_optional(self):
        peer = VPLSPeer(peer_address="10.0.0.2", pw_id=100, pw_state="up")
        assert peer.pw_type is None

    def test_pw_type_set(self):
        peer = VPLSPeer(
            peer_address="10.0.0.2",
            pw_id=100,
            pw_state="up",
            pw_type="ethernet",
        )
        assert peer.pw_type == "ethernet"


class TestVPLSService:
    def test_create_vpls(self):
        vpls = VPLSService(**_valid_vpls_data())
        assert vpls.device_id == "router-01"
        assert vpls.service_name == "VPLS-CUSTOMER-A"
        assert vpls.signaling == "ldp"

    def test_vpls_with_peers(self):
        data = {
            **_valid_vpls_data(),
            "peers": [
                {"peer_address": "10.0.0.2", "pw_id": 100, "pw_state": "up"},
                {"peer_address": "10.0.0.3", "pw_id": 101, "pw_state": "down"},
            ],
        }
        vpls = VPLSService(**data)
        assert len(vpls.peers) == 2
        assert isinstance(vpls.peers[0], VPLSPeer)
        assert vpls.peers[1].pw_state == "down"

    def test_default_peers_empty(self):
        vpls = VPLSService(**_valid_vpls_data())
        assert vpls.peers == []

    def test_default_access_interfaces_empty(self):
        vpls = VPLSService(**_valid_vpls_data())
        assert vpls.access_interfaces == []

    @pytest.mark.parametrize("signaling", ["ldp", "bgp"])
    def test_valid_signaling(self, signaling: str):
        data = {**_valid_vpls_data(), "signaling": signaling}
        vpls = VPLSService(**data)
        assert vpls.signaling == signaling

    def test_invalid_signaling_raises(self):
        data = {**_valid_vpls_data(), "signaling": "rsvp"}
        with pytest.raises(ValidationError):
            VPLSService(**data)

    @pytest.mark.parametrize("encap", ["ethernet", "vlan"])
    def test_valid_encapsulation(self, encap: str):
        data = {**_valid_vpls_data(), "encapsulation": encap}
        vpls = VPLSService(**data)
        assert vpls.encapsulation == encap

    def test_vpls_with_all_fields(self):
        data = {
            **_valid_vpls_data(),
            "service_id": "100",
            "mtu": 1500,
            "encapsulation": "ethernet",
            "bridge_domain_id": 10,
            "access_interfaces": ["GE0/0/1.100", "GE0/0/2.100"],
            "peers": [
                {"peer_address": "10.0.0.2", "pw_id": 100, "pw_state": "up"},
            ],
        }
        vpls = VPLSService(**data)
        assert vpls.mtu == 1500
        assert vpls.bridge_domain_id == 10
        assert len(vpls.access_interfaces) == 2


class TestVPWSService:
    def _valid_data(self) -> dict:
        return {
            "device_id": "router-01",
            "service_name": "VPWS-P2P-01",
            "peer_address": "10.0.0.2",
            "pw_id": 200,
            "pw_type": "ethernet",
            "admin_status": "up",
            "oper_status": "up",
            "access_interface": "GE0/0/3",
        }

    def test_create_vpws(self):
        vpws = VPWSService(**self._valid_data())
        assert vpws.service_name == "VPWS-P2P-01"
        assert vpws.pw_id == 200
        assert vpws.pw_type == "ethernet"
        assert vpws.access_interface == "GE0/0/3"

    @pytest.mark.parametrize("pw_type", ["ethernet", "vlan"])
    def test_valid_pw_types(self, pw_type: str):
        data = {**self._valid_data(), "pw_type": pw_type}
        vpws = VPWSService(**data)
        assert vpws.pw_type == pw_type

    def test_invalid_pw_type_raises(self):
        data = {**self._valid_data(), "pw_type": "atm"}
        with pytest.raises(ValidationError):
            VPWSService(**data)

    def test_optional_fields_default_none(self):
        vpws = VPWSService(**self._valid_data())
        assert vpws.encapsulation is None
        assert vpws.vlan_id is None

    def test_vpws_with_vlan(self):
        data = {**self._valid_data(), "vlan_id": 300, "encapsulation": "dot1q"}
        vpws = VPWSService(**data)
        assert vpws.vlan_id == 300


class TestVPNInstance:
    def _valid_data(self) -> dict:
        return {
            "device_id": "router-01",
            "name": "VPN_CUSTOMER_A",
            "route_distinguisher": "65000:100",
        }

    def test_create_vpn_instance(self):
        vpn = VPNInstance(**self._valid_data())
        assert vpn.name == "VPN_CUSTOMER_A"
        assert vpn.route_distinguisher == "65000:100"

    def test_default_lists_empty(self):
        vpn = VPNInstance(**self._valid_data())
        assert vpn.import_targets == []
        assert vpn.export_targets == []
        assert vpn.interfaces == []
        assert vpn.address_families == []

    def test_vpn_with_route_targets(self):
        data = {
            **self._valid_data(),
            "import_targets": ["65000:100", "65000:200"],
            "export_targets": ["65000:100"],
        }
        vpn = VPNInstance(**data)
        assert len(vpn.import_targets) == 2
        assert vpn.export_targets == ["65000:100"]

    def test_vpn_with_all_fields(self):
        data = {
            **self._valid_data(),
            "import_targets": ["65000:100"],
            "export_targets": ["65000:100"],
            "interfaces": ["GE0/0/1.100", "GE0/0/2.100"],
            "address_families": ["ipv4-unicast", "ipv6-unicast"],
            "route_count": 1500,
        }
        vpn = VPNInstance(**data)
        assert vpn.route_count == 1500
        assert len(vpn.address_families) == 2

    def test_route_count_optional(self):
        vpn = VPNInstance(**self._valid_data())
        assert vpn.route_count is None


class TestServiceEndpoint:
    def test_create_endpoint(self):
        ep = ServiceEndpoint(
            device_id="router-01",
            interface="GE0/0/1",
            role="pe",
        )
        assert ep.device_id == "router-01"
        assert ep.role == "pe"

    @pytest.mark.parametrize("role", ["pe", "ce", "p"])
    def test_valid_roles(self, role: str):
        ep = ServiceEndpoint(
            device_id="router-01",
            interface="GE0/0/1",
            role=role,
        )
        assert ep.role == role

    def test_invalid_role_raises(self):
        with pytest.raises(ValidationError):
            ServiceEndpoint(
                device_id="router-01",
                interface="GE0/0/1",
                role="rr",
            )

    def test_optional_fields(self):
        ep = ServiceEndpoint(
            device_id="router-01",
            interface="GE0/0/1",
            role="pe",
        )
        assert ep.vlan_id is None
        assert ep.ip_address is None


class TestNetworkService:
    def test_create_service(self):
        svc = NetworkService(
            id="svc-001",
            name="Internet Customer A",
            service_type="internet",
            status="active",
        )
        assert svc.id == "svc-001"
        assert svc.service_type == "internet"
        assert svc.status == "active"

    def test_default_endpoints_empty(self):
        svc = NetworkService(
            id="svc-001",
            name="Test",
            service_type="vpls",
            status="active",
        )
        assert svc.endpoints == []

    @pytest.mark.parametrize(
        "stype",
        ["vpls", "vpws", "l3vpn", "internet", "p2p"],
    )
    def test_valid_service_types(self, stype: str):
        svc = NetworkService(
            id="svc-001",
            name="Test",
            service_type=stype,
            status="active",
        )
        assert svc.service_type == stype

    def test_invalid_service_type_raises(self):
        with pytest.raises(ValidationError):
            NetworkService(
                id="svc-001",
                name="Test",
                service_type="mpls-te",
                status="active",
            )

    @pytest.mark.parametrize("status", ["active", "degraded", "down"])
    def test_valid_status_literals(self, status: str):
        svc = NetworkService(
            id="svc-001",
            name="Test",
            service_type="vpls",
            status=status,
        )
        assert svc.status == status

    def test_service_with_endpoints(self):
        svc = NetworkService(
            id="svc-001",
            name="VPLS Customer A",
            service_type="vpls",
            status="active",
            endpoints=[
                {"device_id": "router-01", "interface": "GE0/0/1", "role": "pe"},
                {"device_id": "router-02", "interface": "GE0/0/1", "role": "pe"},
            ],
        )
        assert len(svc.endpoints) == 2
        assert isinstance(svc.endpoints[0], ServiceEndpoint)
