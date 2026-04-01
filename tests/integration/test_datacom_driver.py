from __future__ import annotations

from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import pytest

from src.drivers.datacom.driver import DatacomDriver
from src.ssh_engine.models import CommandResult as SSHCommandResult
from src.ssh_engine.models import Credentials

FIXTURES_DIR = Path(__file__).resolve().parent.parent / "fixtures" / "datacom"

COMMAND_FIXTURE_MAP = {
    "show platform": "show_platform.txt",
    "show interface link": "show_interface_link.txt",
    "show interface utilization": "show_interface_utilization.txt",
    "show link-aggregation brief": "show_link_aggregation_brief.txt",
    "show link-aggregation interfaces": "show_link_aggregation_interfaces.txt",
    "show ip ospf neighbor brief": "show_ip_ospf_neighbor_brief.txt",
    "show ip bgp summary": "show_ip_bgp_summary.txt",
    "show ip bgp neighbor brief": "show_ip_bgp_summary.txt",
    "show ip route": "show_ip_route.txt",
    "show mpls ldp neighbor brief": "show_mpls_ldp_neighbor_brief.txt",
    "show lldp neighbor brief": "show_lldp_neighbor_brief.txt",
    "show ip host-table brief": "show_ip_host_table_brief.txt",
    "show mac-address-table": "show_mac_address_table.txt",
    "show mpls l2vpn vpls-group brief": "show_mpls_l2vpn_vpls-group_brief.txt",
    "show mpls l2vpn vpws-group brief": "show_mpls_l2vpn_vpws-group_brief.txt",
    "show ip interface vrf all brief": "show_ip_interface_vrf_all_brief.txt",
    "show running-config": "",
    "show running-config dot1q": "",
}


def _create_mock_ssh_engine() -> MagicMock:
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
def datacom_driver(
    mock_engine: MagicMock,
    credentials: Credentials,
) -> DatacomDriver:
    return DatacomDriver(host="10.0.0.1", ssh_engine=mock_engine, credentials=credentials)


class TestDatacomDriverDeviceInfo:
    async def test_get_device_info(self, datacom_driver: DatacomDriver) -> None:
        info = await datacom_driver.get_device_info()
        assert info.vendor == "datacom"
        assert info.platform == "DmOS"

    async def test_device_info_has_version(self, datacom_driver: DatacomDriver) -> None:
        info = await datacom_driver.get_device_info()
        assert info.firmware_version != "unknown" or info.model != "unknown"


class TestDatacomDriverInterfaces:
    async def test_get_interfaces_returns_list(
        self, datacom_driver: DatacomDriver
    ) -> None:
        interfaces = await datacom_driver.get_interfaces()
        assert isinstance(interfaces, list)
        assert len(interfaces) > 0

    async def test_interface_has_required_fields(
        self, datacom_driver: DatacomDriver
    ) -> None:
        interfaces = await datacom_driver.get_interfaces()
        for iface in interfaces:
            assert iface.device_id == "10.0.0.1"
            assert iface.name != ""

    async def test_interface_types_classified(
        self, datacom_driver: DatacomDriver
    ) -> None:
        interfaces = await datacom_driver.get_interfaces()
        types = {i.type for i in interfaces}
        assert len(types) >= 1


class TestDatacomDriverOSPF:
    async def test_get_ospf_neighbors(self, datacom_driver: DatacomDriver) -> None:
        neighbors = await datacom_driver.get_ospf_neighbors()
        assert isinstance(neighbors, list)
        assert len(neighbors) > 0

    async def test_ospf_neighbor_has_router_id(
        self, datacom_driver: DatacomDriver
    ) -> None:
        neighbors = await datacom_driver.get_ospf_neighbors()
        for n in neighbors:
            assert n.neighbor_router_id != ""


class TestDatacomDriverBGP:
    async def test_get_bgp_peers(self, datacom_driver: DatacomDriver) -> None:
        peers = await datacom_driver.get_bgp_peers()
        assert isinstance(peers, list)
        assert len(peers) > 0

    async def test_bgp_peer_has_remote_as(
        self, datacom_driver: DatacomDriver
    ) -> None:
        peers = await datacom_driver.get_bgp_peers()
        for p in peers:
            assert p.remote_as > 0


class TestDatacomDriverRouting:
    async def test_get_routing_table(self, datacom_driver: DatacomDriver) -> None:
        routes = await datacom_driver.get_routing_table()
        assert isinstance(routes, list)
        assert len(routes) > 0

    async def test_routes_have_destination(
        self, datacom_driver: DatacomDriver
    ) -> None:
        routes = await datacom_driver.get_routing_table()
        for r in routes:
            assert r.destination != ""


class TestDatacomDriverLAG:
    async def test_get_lag_summary(self, datacom_driver: DatacomDriver) -> None:
        lags = await datacom_driver.get_lag_summary()
        assert isinstance(lags, list)
        assert len(lags) > 0


class TestDatacomDriverMPLS:
    async def test_get_mpls_ldp_sessions(
        self, datacom_driver: DatacomDriver
    ) -> None:
        sessions = await datacom_driver.get_mpls_ldp_sessions()
        assert isinstance(sessions, list)
        assert len(sessions) > 0


class TestDatacomDriverLLDP:
    async def test_get_lldp_neighbors(self, datacom_driver: DatacomDriver) -> None:
        neighbors = await datacom_driver.get_lldp_neighbors()
        assert isinstance(neighbors, list)
        assert len(neighbors) > 0


class TestDatacomDriverL2:
    async def test_get_arp_table(self, datacom_driver: DatacomDriver) -> None:
        entries = await datacom_driver.get_arp_table()
        assert isinstance(entries, list)
        assert len(entries) > 0

    async def test_get_mac_table(self, datacom_driver: DatacomDriver) -> None:
        entries = await datacom_driver.get_mac_table()
        assert isinstance(entries, list)
        assert len(entries) > 0


class TestDatacomDriverServices:
    async def test_get_vpls_services(self, datacom_driver: DatacomDriver) -> None:
        services = await datacom_driver.get_vpls_services()
        assert isinstance(services, list)

    async def test_get_vpws_services(self, datacom_driver: DatacomDriver) -> None:
        services = await datacom_driver.get_vpws_services()
        assert isinstance(services, list)

    async def test_get_vpn_instances(self, datacom_driver: DatacomDriver) -> None:
        vpns = await datacom_driver.get_vpn_instances()
        assert isinstance(vpns, list)
        assert len(vpns) > 0


class TestDatacomDriverConfig:
    async def test_get_running_config(self, datacom_driver: DatacomDriver) -> None:
        config = await datacom_driver.get_running_config()
        assert isinstance(config, str)


class TestDatacomDriverFactory:
    def test_driver_registered(self) -> None:
        import src.drivers.datacom  # noqa: F401
        from src.drivers.factory import DRIVER_REGISTRY

        assert "datacom" in DRIVER_REGISTRY

    def test_get_driver_returns_datacom(
        self,
        mock_engine: MagicMock,
        credentials: Credentials,
    ) -> None:
        import src.drivers.datacom  # noqa: F401
        from src.drivers.factory import get_driver

        driver = get_driver(
            "datacom",
            host="10.0.0.1",
            ssh_engine=mock_engine,
            credentials=credentials,
        )
        assert isinstance(driver, DatacomDriver)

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
