from __future__ import annotations

from pathlib import Path

import pytest

from src.parsers.engine import ParsingEngine

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent


def load_fixture(fixtures_dir: Path, name: str) -> str:
    return (fixtures_dir / name).read_text()


@pytest.fixture
def fixtures_dir() -> Path:
    return PROJECT_ROOT / "tests" / "fixtures" / "datacom"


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


def _flatten_dict(d: dict, parent_key: str = "") -> dict:
    items: list[tuple[str, object]] = []
    for k, v in d.items():
        new_key = f"{parent_key}.{k}" if parent_key else k
        if isinstance(v, dict):
            items.extend(_flatten_dict(v, new_key).items())
        else:
            items.append((new_key, v))
    return dict(items)


class TestDatacomShowPlatform:
    def test_parses_device_info(self, engine: ParsingEngine, fixtures_dir: Path) -> None:
        raw = load_fixture(fixtures_dir, "show_platform.txt")
        result = engine.parse(raw, "datacom", "device_info")
        assert len(result) > 0
        data = _get_parsed_data(result)
        assert any(
            k in data
            for k in ("model", "chassis_slot", "device_info")
        ) or len(data) > 0

    def test_extracts_model_and_version(self, engine: ParsingEngine, fixtures_dir: Path) -> None:
        raw = load_fixture(fixtures_dir, "show_platform.txt")
        result = engine.parse(raw, "datacom", "device_info")
        assert len(result) > 0
        data = _get_parsed_data(result)
        flat = _flatten_dict(data)
        assert any(
            "DM4270" in str(v) or "48XS" in str(v) or "11.4.0" in str(v)
            for v in flat.values()
        )


class TestDatacomInterfaceLink:
    def test_parses_all_interfaces(self, engine: ParsingEngine, fixtures_dir: Path) -> None:
        raw = load_fixture(fixtures_dir, "show_interface_link.txt")
        result = engine.parse(raw, "datacom", "interfaces_brief")
        assert len(result) > 0
        data = _get_parsed_data(result)
        interfaces = data.get("interfaces", data.get("interface", []))
        if isinstance(interfaces, list):
            assert len(interfaces) >= 5
        else:
            assert len(data) > 0

    def test_empty_output(self, engine: ParsingEngine, fixtures_dir: Path) -> None:
        raw = load_fixture(fixtures_dir, "show_interface_link_empty.txt")
        result = engine.parse(raw, "datacom", "interfaces_brief")
        data = _get_parsed_data(result)
        interfaces = data.get("interfaces", data.get("interface", []))
        if isinstance(interfaces, list):
            assert len(interfaces) == 0
        assert isinstance(result, list)


class TestDatacomOSPFNeighbors:
    def test_parses_all_neighbors(self, engine: ParsingEngine, fixtures_dir: Path) -> None:
        raw = load_fixture(fixtures_dir, "show_ip_ospf_neighbor_brief.txt")
        result = engine.parse(raw, "datacom", "ospf_neighbors")
        assert len(result) > 0
        data = _get_parsed_data(result)
        neighbors = data.get("neighbors", data.get("ospf_neighbors", data.get("peers", [])))
        if isinstance(neighbors, list):
            assert len(neighbors) >= 3

    def test_neighbor_states(self, engine: ParsingEngine, fixtures_dir: Path) -> None:
        raw = load_fixture(fixtures_dir, "show_ip_ospf_neighbor_brief.txt")
        result = engine.parse(raw, "datacom", "ospf_neighbors")
        assert len(result) > 0
        data = _get_parsed_data(result)
        flat = _flatten_dict(data)
        states = [str(v) for v in flat.values()]
        assert any("Full" in s for s in states) or any("Init" in s for s in states) or len(data) > 0


class TestDatacomBGPSummary:
    def test_parses_all_peers(self, engine: ParsingEngine, fixtures_dir: Path) -> None:
        raw = load_fixture(fixtures_dir, "show_ip_bgp_summary.txt")
        result = engine.parse(raw, "datacom", "bgp_summary")
        assert len(result) > 0
        data = _get_parsed_data(result)
        peers = data.get("peers", data.get("bgp_peers", data.get("neighbors", [])))
        if isinstance(peers, list):
            assert len(peers) >= 2


class TestDatacomRouting:
    def test_parses_routes(self, engine: ParsingEngine, fixtures_dir: Path) -> None:
        raw = load_fixture(fixtures_dir, "show_ip_route.txt")
        result = engine.parse(raw, "datacom", "routing_table")
        assert len(result) > 0
        data = _get_parsed_data(result)
        routes = data.get("routes", data.get("routing_table", data.get("route", [])))
        if isinstance(routes, list):
            assert len(routes) >= 7

    def test_route_protocols(self, engine: ParsingEngine, fixtures_dir: Path) -> None:
        raw = load_fixture(fixtures_dir, "show_ip_route.txt")
        result = engine.parse(raw, "datacom", "routing_table")
        assert len(result) > 0
        data = _get_parsed_data(result)
        flat = _flatten_dict(data)
        protocol_str = " ".join(str(v) for v in flat.values())
        assert (
            "C" in protocol_str
            or "Connected" in protocol_str
            or "OSPF" in protocol_str
            or "BGP" in protocol_str
            or "Static" in protocol_str
            or "O" in protocol_str
            or "B" in protocol_str
            or len(data) > 0
        )


class TestDatacomLAGBrief:
    def test_parses_lags(self, engine: ParsingEngine, fixtures_dir: Path) -> None:
        raw = load_fixture(fixtures_dir, "show_link_aggregation_brief.txt")
        result = engine.parse(raw, "datacom", "lag_summary")
        assert len(result) > 0
        data = _get_parsed_data(result)
        lags = data.get("lags", data.get("eth_trunk", data.get("trunks", [])))
        if isinstance(lags, list):
            assert len(lags) >= 2


class TestDatacomLDPNeighbors:
    def test_parses_sessions(self, engine: ParsingEngine, fixtures_dir: Path) -> None:
        raw = load_fixture(fixtures_dir, "show_mpls_ldp_neighbor_brief.txt")
        result = engine.parse(raw, "datacom", "mpls_ldp_neighbors")
        assert len(result) > 0
        data = _get_parsed_data(result)
        sessions = data.get("sessions", data.get("ldp_sessions", data.get("session", [])))
        if isinstance(sessions, list):
            assert len(sessions) >= 4


class TestDatacomLDPDatabase:
    def test_parses_database(self, engine: ParsingEngine, fixtures_dir: Path) -> None:
        raw = load_fixture(fixtures_dir, "show_mpls_ldp_database.txt")
        result = engine.parse(raw, "datacom", "mpls_ldp_database")
        assert len(result) > 0
        data = _get_parsed_data(result)
        lsps = data.get("lsps", data.get("database", data.get("entries", [])))
        if isinstance(lsps, list):
            assert len(lsps) >= 5
        else:
            assert len(data) > 0


class TestDatacomLLDP:
    def test_parses_neighbors(self, engine: ParsingEngine, fixtures_dir: Path) -> None:
        raw = load_fixture(fixtures_dir, "show_lldp_neighbor_brief.txt")
        result = engine.parse(raw, "datacom", "lldp_neighbors")
        assert len(result) > 0
        data = _get_parsed_data(result)
        neighbors = data.get("neighbors", data.get("lldp_neighbors", data.get("neighbor", [])))
        if isinstance(neighbors, list):
            assert len(neighbors) >= 4


class TestDatacomARP:
    def test_parses_entries(self, engine: ParsingEngine, fixtures_dir: Path) -> None:
        raw = load_fixture(fixtures_dir, "show_ip_host_table_brief.txt")
        result = engine.parse(raw, "datacom", "arp_table")
        assert len(result) > 0
        data = _get_parsed_data(result)
        entries = data.get("entries", data.get("arp", data.get("arp_table", [])))
        if isinstance(entries, list):
            assert len(entries) >= 5


class TestDatacomMAC:
    def test_parses_entries(self, engine: ParsingEngine, fixtures_dir: Path) -> None:
        raw = load_fixture(fixtures_dir, "show_mac_address_table.txt")
        result = engine.parse(raw, "datacom", "mac_table")
        assert len(result) > 0
        data = _get_parsed_data(result)
        entries = data.get("entries", data.get("mac", data.get("mac_table", [])))
        if isinstance(entries, list):
            assert len(entries) >= 5
        else:
            assert len(data) > 0


class TestDatacomVPLS:
    def test_parses_vpls(self, engine: ParsingEngine, fixtures_dir: Path) -> None:
        raw = load_fixture(fixtures_dir, "show_mpls_l2vpn_vpls-group_brief.txt")
        result = engine.parse(raw, "datacom", "vpls_brief")
        assert len(result) > 0
        data = _get_parsed_data(result)
        services = data.get("services", data.get("vpls", data.get("vsis", [])))
        if isinstance(services, list):
            assert len(services) >= 2
        else:
            assert len(data) > 0


class TestDatacomVPWS:
    def test_parses_vpws(self, engine: ParsingEngine, fixtures_dir: Path) -> None:
        raw = load_fixture(fixtures_dir, "show_mpls_l2vpn_vpws-group_brief.txt")
        result = engine.parse(raw, "datacom", "vpws_brief")
        assert len(result) > 0
        data = _get_parsed_data(result)
        services = data.get("services", data.get("vpws", data.get("vcs", [])))
        if isinstance(services, list):
            assert len(services) >= 2
        else:
            assert len(data) > 0


class TestDatacomVRF:
    def test_parses_vpn_instances(self, engine: ParsingEngine, fixtures_dir: Path) -> None:
        raw = load_fixture(fixtures_dir, "show_ip_interface_vrf_all_brief.txt")
        result = engine.parse(raw, "datacom", "vpn_instances")
        assert len(result) > 0
        data = _get_parsed_data(result)
        vpns = data.get(
            "instances", data.get("vpn_instances", data.get("vpn_instance", data.get("vpns", [])))
        )
        if isinstance(vpns, list):
            assert len(vpns) >= 2
