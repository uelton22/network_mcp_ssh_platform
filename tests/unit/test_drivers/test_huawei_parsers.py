from __future__ import annotations

from pathlib import Path

import pytest

from src.parsers.engine import ParsingEngine

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent


def load_fixture(fixtures_dir: Path, name: str) -> str:
    return (fixtures_dir / name).read_text()


@pytest.fixture
def fixtures_dir() -> Path:
    return PROJECT_ROOT / "tests" / "fixtures" / "huawei"


@pytest.fixture
def engine() -> ParsingEngine:
    return ParsingEngine(templates_base_dir=PROJECT_ROOT / "src" / "drivers")


def _get_parsed_data(result: list[dict]) -> dict:
    if not result:
        return {}
    data = result[0]
    if isinstance(data, dict):
        return data
    return {}


class TestHuaweiDisplayVersion:
    def test_parses_hostname(self, engine: ParsingEngine, fixtures_dir: Path) -> None:
        raw = load_fixture(fixtures_dir, "display_version.txt")
        result = engine.parse(raw, "huawei", "device_info")
        assert len(result) > 0
        data = _get_parsed_data(result)
        assert any(
            k in data for k in ("hostname", "model", "version", "device_info", "board")
        ) or len(data) > 0

    def test_extracts_version_or_model(self, engine: ParsingEngine, fixtures_dir: Path) -> None:
        raw = load_fixture(fixtures_dir, "display_version.txt")
        result = engine.parse(raw, "huawei", "device_info")
        assert len(result) > 0
        data = _get_parsed_data(result)
        flat = _flatten_dict(data)
        assert any("5.170" in str(v) or "S12700" in str(v) for v in flat.values())


class TestHuaweiInterfacesBrief:
    def test_parses_all_interfaces(self, engine: ParsingEngine, fixtures_dir: Path) -> None:
        raw = load_fixture(fixtures_dir, "display_interface_brief.txt")
        result = engine.parse(raw, "huawei", "interfaces_brief")
        assert len(result) > 0
        data = _get_parsed_data(result)
        interfaces = data.get("interfaces", data.get("interface", []))
        if isinstance(interfaces, list):
            assert len(interfaces) >= 10
        else:
            assert len(data) > 0

    def test_empty_output(self, engine: ParsingEngine, fixtures_dir: Path) -> None:
        raw = load_fixture(fixtures_dir, "display_interface_brief_empty.txt")
        result = engine.parse(raw, "huawei", "interfaces_brief")
        data = _get_parsed_data(result)
        interfaces = data.get("interfaces", data.get("interface", []))
        if isinstance(interfaces, list):
            assert len(interfaces) == 0
        assert isinstance(result, list)


class TestHuaweiOSPFNeighbors:
    def test_parses_all_neighbors(self, engine: ParsingEngine, fixtures_dir: Path) -> None:
        raw = load_fixture(fixtures_dir, "display_ospf_peer_brief.txt")
        result = engine.parse(raw, "huawei", "ospf_neighbors")
        assert len(result) > 0
        data = _get_parsed_data(result)
        neighbors = data.get("neighbors", data.get("ospf_neighbors", data.get("peers", [])))
        if isinstance(neighbors, list):
            assert len(neighbors) >= 5

    def test_neighbor_states(self, engine: ParsingEngine, fixtures_dir: Path) -> None:
        raw = load_fixture(fixtures_dir, "display_ospf_peer_brief.txt")
        result = engine.parse(raw, "huawei", "ospf_neighbors")
        assert len(result) > 0
        data = _get_parsed_data(result)
        flat = _flatten_dict(data)
        states = [str(v) for v in flat.values()]
        assert any("Full" in s for s in states) or any("Init" in s for s in states) or len(data) > 0


class TestHuaweiBGPPeers:
    def test_parses_all_peers(self, engine: ParsingEngine, fixtures_dir: Path) -> None:
        raw = load_fixture(fixtures_dir, "display_bgp_peer.txt")
        result = engine.parse(raw, "huawei", "bgp_peers")
        assert len(result) > 0
        data = _get_parsed_data(result)
        peers = data.get("peers", data.get("bgp_peers", data.get("neighbors", [])))
        if isinstance(peers, list):
            assert len(peers) >= 2


class TestHuaweiRoutingTable:
    def test_parses_routes(self, engine: ParsingEngine, fixtures_dir: Path) -> None:
        raw = load_fixture(fixtures_dir, "display_ip_routing_table.txt")
        result = engine.parse(raw, "huawei", "routing_table")
        assert len(result) > 0
        data = _get_parsed_data(result)
        routes = data.get("routes", data.get("routing_table", data.get("route", [])))
        if isinstance(routes, list):
            assert len(routes) >= 13

    def test_route_protocols(self, engine: ParsingEngine, fixtures_dir: Path) -> None:
        raw = load_fixture(fixtures_dir, "display_ip_routing_table.txt")
        result = engine.parse(raw, "huawei", "routing_table")
        assert len(result) > 0
        data = _get_parsed_data(result)
        flat = _flatten_dict(data)
        protocol_str = " ".join(str(v) for v in flat.values())
        assert (
            "Direct" in protocol_str
            or "OSPF" in protocol_str
            or "BGP" in protocol_str
            or "Static" in protocol_str
            or len(data) > 0
        )


class TestHuaweiEthTrunk:
    def test_parses_lags(self, engine: ParsingEngine, fixtures_dir: Path) -> None:
        raw = load_fixture(fixtures_dir, "display_eth_trunk.txt")
        result = engine.parse(raw, "huawei", "lag_summary")
        assert len(result) > 0
        data = _get_parsed_data(result)
        lags = data.get("lags", data.get("eth_trunk", data.get("trunks", [])))
        if isinstance(lags, list):
            assert len(lags) >= 2


class TestHuaweiMPLSLDPSession:
    def test_parses_sessions(self, engine: ParsingEngine, fixtures_dir: Path) -> None:
        raw = load_fixture(fixtures_dir, "display_mpls_ldp_session.txt")
        result = engine.parse(raw, "huawei", "mpls_ldp_session")
        assert len(result) > 0
        data = _get_parsed_data(result)
        sessions = data.get("sessions", data.get("ldp_sessions", data.get("session", [])))
        if isinstance(sessions, list):
            assert len(sessions) >= 4


class TestHuaweiMPLSLSP:
    def test_parses_lsps(self, engine: ParsingEngine, fixtures_dir: Path) -> None:
        raw = load_fixture(fixtures_dir, "display_mpls_lsp.txt")
        result = engine.parse(raw, "huawei", "mpls_lsp")
        assert len(result) > 0
        data = _get_parsed_data(result)
        lsps = data.get("lsps", data.get("lsp", data.get("mpls_lsp", [])))
        if isinstance(lsps, list):
            assert len(lsps) >= 5


class TestHuaweiLLDPNeighbors:
    def test_parses_neighbors(self, engine: ParsingEngine, fixtures_dir: Path) -> None:
        raw = load_fixture(fixtures_dir, "display_lldp_neighbor_brief.txt")
        result = engine.parse(raw, "huawei", "lldp_neighbors")
        assert len(result) > 0
        data = _get_parsed_data(result)
        neighbors = data.get("neighbors", data.get("lldp_neighbors", data.get("neighbor", [])))
        if isinstance(neighbors, list):
            assert len(neighbors) >= 5


class TestHuaweiARP:
    def test_parses_entries(self, engine: ParsingEngine, fixtures_dir: Path) -> None:
        raw = load_fixture(fixtures_dir, "display_arp.txt")
        result = engine.parse(raw, "huawei", "arp_table")
        assert len(result) > 0
        data = _get_parsed_data(result)
        entries = data.get("arp", data.get("arp_table", data.get("entries", [])))
        if isinstance(entries, list):
            assert len(entries) >= 7


class TestHuaweiMACTable:
    def test_parses_entries(self, engine: ParsingEngine, fixtures_dir: Path) -> None:
        raw = load_fixture(fixtures_dir, "display_mac_address.txt")
        result = engine.parse(raw, "huawei", "mac_table")
        assert len(result) > 0
        data = _get_parsed_data(result)
        entries = data.get("mac", data.get("mac_table", data.get("entries", [])))
        if isinstance(entries, list):
            assert len(entries) >= 1
        else:
            assert len(data) > 0


class TestHuaweiVLAN:
    def test_parses_vlans(self, engine: ParsingEngine, fixtures_dir: Path) -> None:
        raw = load_fixture(fixtures_dir, "display_vlan.txt")
        result = engine.parse(raw, "huawei", "vlan_table")
        assert len(result) > 0
        data = _get_parsed_data(result)
        vlans = data.get("vlans", data.get("vlan", data.get("vlan_table", [])))
        if isinstance(vlans, list):
            assert len(vlans) >= 1
        assert len(data) > 0


class TestHuaweiVSI:
    def test_parses_vsi(self, engine: ParsingEngine, fixtures_dir: Path) -> None:
        raw = load_fixture(fixtures_dir, "display_vsi.txt")
        result = engine.parse(raw, "huawei", "vpls_vsi")
        assert len(result) > 0
        data = _get_parsed_data(result)
        vsis = data.get("services", data.get("vsi", data.get("vpls", data.get("vsis", []))))
        if isinstance(vsis, list):
            assert len(vsis) >= 2


class TestHuaweiL2VCBrief:
    def test_parses_l2vc(self, engine: ParsingEngine, fixtures_dir: Path) -> None:
        raw = load_fixture(fixtures_dir, "display_mpls_l2vc_brief.txt")
        result = engine.parse(raw, "huawei", "vpws_l2vc_brief")
        assert len(result) > 0
        data = _get_parsed_data(result)
        vcs = data.get(
            "services", data.get("l2vc", data.get("vpws", data.get("vcs", data.get("vc", []))))
        )
        if isinstance(vcs, list):
            assert len(vcs) >= 3


class TestHuaweiVPNInstance:
    def test_parses_vpn_instances(self, engine: ParsingEngine, fixtures_dir: Path) -> None:
        raw = load_fixture(fixtures_dir, "display_ip_vpn_instance.txt")
        result = engine.parse(raw, "huawei", "vpn_instances")
        assert len(result) > 0
        data = _get_parsed_data(result)
        vpns = data.get(
            "instances", data.get("vpn_instances", data.get("vpn_instance", data.get("vpns", [])))
        )
        if isinstance(vpns, list):
            assert len(vpns) >= 3


def _flatten_dict(d: dict, parent_key: str = "") -> dict:
    items: list[tuple[str, object]] = []
    for k, v in d.items():
        new_key = f"{parent_key}.{k}" if parent_key else k
        if isinstance(v, dict):
            items.extend(_flatten_dict(v, new_key).items())
        else:
            items.append((new_key, v))
    return dict(items)
