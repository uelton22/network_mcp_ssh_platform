from __future__ import annotations

from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import pytest

from src.drivers.huawei.driver import HuaweiDriver
from src.ssh_engine.models import CommandResult as SSHCommandResult
from src.ssh_engine.models import Credentials

FIXTURES_DIR = Path(__file__).resolve().parent.parent / "fixtures" / "huawei"

# Map CLI commands to fixture files
COMMAND_FIXTURE_MAP = {
    "display version": "display_version.txt",
    "display interface brief": "display_interface_brief.txt",
    "display ip interface brief": "display_ip_interface_brief.txt",
    "display eth-trunk": "display_eth_trunk.txt",
    "display ospf peer brief": "display_ospf_peer_brief.txt",
    "display bgp peer": "display_bgp_peer.txt",
    "display ip routing-table": "display_ip_routing_table.txt",
    "display mpls ldp session": "display_mpls_ldp_session.txt",
    "display mpls lsp": "display_mpls_lsp.txt",
    "display lldp neighbor brief": "display_lldp_neighbor_brief.txt",
    "display arp": "display_arp.txt",
    "display mac-address": "display_mac_address.txt",
    "display vlan": "display_vlan.txt",
    "display vsi": "display_vsi.txt",
    "display mpls l2vc brief": "display_mpls_l2vc_brief.txt",
    "display ip vpn-instance": "display_ip_vpn_instance.txt",
    "display current-configuration": "empty_config",
}


def _create_mock_ssh_engine() -> MagicMock:
    """Create a mock SSH engine that returns fixture data."""

    async def mock_execute(host, vendor, command, credentials, **kwargs):
        fixture_name = COMMAND_FIXTURE_MAP.get(command)
        if fixture_name and not fixture_name.startswith("#"):
            fixture_path = FIXTURES_DIR / fixture_name
            raw_output = fixture_path.read_text() if fixture_path.exists() else ""
        else:
            raw_output = ""
        return SSHCommandResult(
            command=command,
            raw_output=raw_output,
            elapsed_time=0.01,
            failed=False,
        )

    engine = MagicMock()
    engine.execute_command = AsyncMock(side_effect=mock_execute)
    return engine


@pytest.fixture
def credentials() -> Credentials:
    return Credentials(username="admin", password="admin123")


@pytest.fixture
def mock_engine() -> MagicMock:
    return _create_mock_ssh_engine()


@pytest.fixture
def huawei_driver(
    mock_engine: MagicMock,
    credentials: Credentials,
) -> HuaweiDriver:
    return HuaweiDriver(host="10.0.0.1", ssh_engine=mock_engine, credentials=credentials)


class TestHuaweiDriverDeviceInfo:
    async def test_get_device_info(self, huawei_driver: HuaweiDriver) -> None:
        info = await huawei_driver.get_device_info()
        assert info.vendor == "huawei"
        assert info.platform == "VRP"

    async def test_device_info_has_version(self, huawei_driver: HuaweiDriver) -> None:
        info = await huawei_driver.get_device_info()
        assert info.firmware_version != "unknown" or info.model != "unknown"


class TestHuaweiDriverInterfaces:
    async def test_get_interfaces_returns_list(
        self, huawei_driver: HuaweiDriver
    ) -> None:
        interfaces = await huawei_driver.get_interfaces()
        assert isinstance(interfaces, list)
        assert len(interfaces) > 0

    async def test_interface_has_required_fields(
        self, huawei_driver: HuaweiDriver
    ) -> None:
        interfaces = await huawei_driver.get_interfaces()
        for iface in interfaces:
            assert iface.device_id == "10.0.0.1"
            assert iface.name != ""

    async def test_interface_types_classified(
        self, huawei_driver: HuaweiDriver
    ) -> None:
        interfaces = await huawei_driver.get_interfaces()
        types = {i.type for i in interfaces}
        assert len(types) > 1


class TestHuaweiDriverOSPF:
    async def test_get_ospf_neighbors(self, huawei_driver: HuaweiDriver) -> None:
        neighbors = await huawei_driver.get_ospf_neighbors()
        assert isinstance(neighbors, list)
        assert len(neighbors) > 0

    async def test_ospf_neighbor_has_router_id(
        self, huawei_driver: HuaweiDriver
    ) -> None:
        neighbors = await huawei_driver.get_ospf_neighbors()
        for n in neighbors:
            assert n.neighbor_router_id != ""


class TestHuaweiDriverBGP:
    async def test_get_bgp_peers(self, huawei_driver: HuaweiDriver) -> None:
        peers = await huawei_driver.get_bgp_peers()
        assert isinstance(peers, list)
        assert len(peers) > 0

    async def test_bgp_peer_has_remote_as(
        self, huawei_driver: HuaweiDriver
    ) -> None:
        peers = await huawei_driver.get_bgp_peers()
        for p in peers:
            assert p.remote_as > 0


class TestHuaweiDriverRouting:
    async def test_get_routing_table(self, huawei_driver: HuaweiDriver) -> None:
        routes = await huawei_driver.get_routing_table()
        assert isinstance(routes, list)
        assert len(routes) > 0

    async def test_routes_have_destination(
        self, huawei_driver: HuaweiDriver
    ) -> None:
        routes = await huawei_driver.get_routing_table()
        for r in routes:
            assert r.destination != ""


class TestHuaweiDriverLAG:
    async def test_get_lag_summary(self, huawei_driver: HuaweiDriver) -> None:
        lags = await huawei_driver.get_lag_summary()
        assert isinstance(lags, list)
        assert len(lags) > 0


class TestHuaweiDriverMPLS:
    async def test_get_mpls_ldp_sessions(
        self, huawei_driver: HuaweiDriver
    ) -> None:
        sessions = await huawei_driver.get_mpls_ldp_sessions()
        assert isinstance(sessions, list)
        assert len(sessions) > 0

    async def test_get_mpls_lsp(self, huawei_driver: HuaweiDriver) -> None:
        lsps = await huawei_driver.get_mpls_lsp()
        assert isinstance(lsps, list)
        assert len(lsps) > 0


class TestHuaweiDriverLLDP:
    async def test_get_lldp_neighbors(self, huawei_driver: HuaweiDriver) -> None:
        neighbors = await huawei_driver.get_lldp_neighbors()
        assert isinstance(neighbors, list)
        assert len(neighbors) > 0


class TestHuaweiDriverL2:
    async def test_get_arp_table(self, huawei_driver: HuaweiDriver) -> None:
        entries = await huawei_driver.get_arp_table()
        assert isinstance(entries, list)
        assert len(entries) > 0

    async def test_get_mac_table(self, huawei_driver: HuaweiDriver) -> None:
        entries = await huawei_driver.get_mac_table()
        assert isinstance(entries, list)
        assert len(entries) > 0

    async def test_get_vlan_table(self, huawei_driver: HuaweiDriver) -> None:
        vlans = await huawei_driver.get_vlan_table()
        assert isinstance(vlans, list)
        assert len(vlans) > 0


class TestHuaweiDriverServices:
    async def test_get_vpls_services(self, huawei_driver: HuaweiDriver) -> None:
        services = await huawei_driver.get_vpls_services()
        assert isinstance(services, list)
        assert len(services) > 0

    async def test_get_vpws_services(self, huawei_driver: HuaweiDriver) -> None:
        services = await huawei_driver.get_vpws_services()
        assert isinstance(services, list)
        assert len(services) > 0

    async def test_get_vpn_instances(self, huawei_driver: HuaweiDriver) -> None:
        vpns = await huawei_driver.get_vpn_instances()
        assert isinstance(vpns, list)
        assert len(vpns) > 0


class TestHuaweiDriverConfig:
    async def test_get_running_config(self, huawei_driver: HuaweiDriver) -> None:
        config = await huawei_driver.get_running_config()
        assert isinstance(config, str)


class TestHuaweiDriverFactory:
    def test_driver_registered(self) -> None:
        import src.drivers.huawei  # noqa: F401
        from src.drivers.factory import DRIVER_REGISTRY

        assert "huawei" in DRIVER_REGISTRY

    def test_get_driver_returns_huawei(
        self,
        mock_engine: MagicMock,
        credentials: Credentials,
    ) -> None:
        import src.drivers.huawei  # noqa: F401
        from src.drivers.factory import get_driver

        driver = get_driver(
            "huawei",
            host="10.0.0.1",
            ssh_engine=mock_engine,
            credentials=credentials,
        )
        assert isinstance(driver, HuaweiDriver)

    def test_unsupported_vendor_raises(
        self,
        mock_engine: MagicMock,
        credentials: Credentials,
    ) -> None:
        from src.drivers.factory import UnsupportedVendorError, get_driver

        with pytest.raises(UnsupportedVendorError):
            get_driver(
                "unknown_vendor",
                host="10.0.0.1",
                ssh_engine=mock_engine,
                credentials=credentials,
            )
