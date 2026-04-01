from __future__ import annotations

import json
from pathlib import Path
from typing import Any
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from mcp.server.fastmcp import FastMCP

from src.drivers.huawei.driver import HuaweiDriver
from src.mcp_server.tools.command_tools import register_command_tools
from src.mcp_server.tools.device_tools import register_device_tools
from src.mcp_server.tools.diagnostic_tools import register_diagnostic_tools
from src.mcp_server.tools.discovery_tools import register_discovery_tools
from src.mcp_server.tools.interface_tools import register_interface_tools
from src.mcp_server.tools.l2_tools import register_l2_tools
from src.mcp_server.tools.lag_tools import register_lag_tools
from src.mcp_server.tools.mpls_tools import register_mpls_tools
from src.mcp_server.tools.routing_tools import register_routing_tools
from src.mcp_server.tools.service_tools import register_service_tools
from src.ssh_engine.models import CommandResult as SSHCommandResult
from src.ssh_engine.models import Credentials

FIXTURES_DIR = Path(__file__).resolve().parent.parent / "fixtures" / "huawei"


def _extract_result(raw: Any) -> dict:
    """Extract dict from FastMCP call_tool result (list[TextContent])."""
    if isinstance(raw, dict):
        return raw
    if isinstance(raw, list) and len(raw) > 0:
        text = raw[0].text
        return json.loads(text)
    return {}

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
    "display current-configuration": "",
}


def _create_mock_ssh_engine():
    engine = MagicMock()

    async def mock_execute(host, vendor, command, credentials, **kw):
        fixture_name = COMMAND_FIXTURE_MAP.get(command)
        if fixture_name:
            fp = FIXTURES_DIR / fixture_name
            raw = fp.read_text() if fp.exists() else ""
        else:
            raw = ""
        return SSHCommandResult(
            command=command,
            raw_output=raw,
            elapsed_time=0.01,
            failed=False,
        )

    engine.execute_command = AsyncMock(side_effect=mock_execute)
    return engine


@pytest.fixture
def mock_huawei_driver():
    return HuaweiDriver(
        host="10.0.0.1",
        ssh_engine=_create_mock_ssh_engine(),
        credentials=Credentials(username="admin", password="admin123"),
    )


@pytest.fixture
def mcp_server() -> FastMCP:
    server = FastMCP("test-server")
    register_device_tools(server)
    register_interface_tools(server)
    register_lag_tools(server)
    register_routing_tools(server)
    register_mpls_tools(server)
    register_l2_tools(server)
    register_service_tools(server)
    register_command_tools(server)
    register_diagnostic_tools(server)
    register_discovery_tools(server)
    return server


EXPECTED_TOOLS = [
    "get_device_info",
    "get_device_config",
    "get_full_device_state",
    "get_interfaces",
    "get_interface_detail",
    "get_interface_counters",
    "get_lag_summary",
    "get_lag_members",
    "get_ospf_neighbors",
    "get_bgp_peers",
    "get_routing_table",
    "get_mpls_ldp_sessions",
    "get_mpls_lsp",
    "get_mac_table",
    "get_arp_table",
    "get_vlan_table",
    "get_lldp_neighbors",
    "get_vpls_services",
    "get_vpws_services",
    "get_vpn_instances",
    "run_command",
    "run_commands",
    "backup_config",
    "ping",
    "traceroute",
    "detect_device_vendor",
    "bulk_detect_vendors",
]


class TestMCPToolRegistration:
    async def test_all_tools_registered(self, mcp_server: FastMCP) -> None:
        tools = await mcp_server.list_tools()
        tool_names = [t.name for t in tools]
        for name in EXPECTED_TOOLS:
            assert name in tool_names, f"Tool '{name}' not registered"

    async def test_tool_count(self, mcp_server: FastMCP) -> None:
        tools = await mcp_server.list_tools()
        assert len(tools) == 27

    async def test_tools_have_descriptions(
        self, mcp_server: FastMCP,
    ) -> None:
        tools = await mcp_server.list_tools()
        for tool in tools:
            assert tool.description, (
                f"Tool '{tool.name}' has no description"
            )

    async def test_tools_have_input_schema(
        self, mcp_server: FastMCP,
    ) -> None:
        tools = await mcp_server.list_tools()
        for tool in tools:
            assert tool.inputSchema is not None, (
                f"Tool '{tool.name}' has no inputSchema"
            )

    async def test_all_tools_require_device_param(
        self, mcp_server: FastMCP,
    ) -> None:
        tools = await mcp_server.list_tools()
        skip = {"bulk_detect_vendors"}
        for tool in tools:
            if tool.name in skip:
                continue
            props = tool.inputSchema.get("properties", {})
            assert "device" in props, (
                f"Tool '{tool.name}' missing 'device' parameter"
            )

    async def test_device_tools_have_vendor_param(
        self, mcp_server: FastMCP,
    ) -> None:
        tools = await mcp_server.list_tools()
        skip = {"detect_device_vendor", "bulk_detect_vendors"}
        for tool in tools:
            if tool.name in skip:
                continue
            props = tool.inputSchema.get("properties", {})
            assert "vendor" in props, (
                f"Tool '{tool.name}' missing 'vendor' parameter"
            )


class TestMCPToolExecution:
    """Test actual tool execution with a mocked Huawei driver."""

    async def test_get_device_info_returns_data(
        self, mock_huawei_driver,
    ) -> None:
        with patch(
            "src.mcp_server.tools.device_tools.get_driver_for_device",
            new_callable=AsyncMock,
            return_value=mock_huawei_driver,
        ), patch(
            "src.mcp_server.tools.device_tools.get_ssh_engine",
        ), patch(
            "src.mcp_server.tools.device_tools.get_credentials",
        ), patch(
            "src.mcp_server.tools.device_tools.get_vendor_resolver",
        ):
            server = FastMCP("test")
            register_device_tools(server)
            raw = await server.call_tool(
                "get_device_info", {"device": "10.0.0.1"},
            )
            result = _extract_result(raw)
            assert "hostname" in result

    async def test_get_interfaces_returns_list(
        self, mock_huawei_driver,
    ) -> None:
        with patch(
            "src.mcp_server.tools.interface_tools.get_driver_for_device",
            new_callable=AsyncMock,
            return_value=mock_huawei_driver,
        ), patch(
            "src.mcp_server.tools.interface_tools.get_ssh_engine",
        ), patch(
            "src.mcp_server.tools.interface_tools.get_credentials",
        ), patch(
            "src.mcp_server.tools.interface_tools.get_vendor_resolver",
        ):
            server = FastMCP("test")
            register_interface_tools(server)
            raw = await server.call_tool(
                "get_interfaces", {"device": "10.0.0.1"},
            )
            result = _extract_result(raw)
            assert "interfaces" in result
            assert isinstance(result["interfaces"], list)

    async def test_get_ospf_neighbors_returns_list(
        self, mock_huawei_driver,
    ) -> None:
        with patch(
            "src.mcp_server.tools.routing_tools.get_driver_for_device",
            new_callable=AsyncMock,
            return_value=mock_huawei_driver,
        ), patch(
            "src.mcp_server.tools.routing_tools.get_ssh_engine",
        ), patch(
            "src.mcp_server.tools.routing_tools.get_credentials",
        ), patch(
            "src.mcp_server.tools.routing_tools.get_vendor_resolver",
        ):
            server = FastMCP("test")
            register_routing_tools(server)
            raw = await server.call_tool(
                "get_ospf_neighbors", {"device": "10.0.0.1"},
            )
            result = _extract_result(raw)
            assert "ospf_neighbors" in result

    async def test_get_bgp_peers_returns_list(
        self, mock_huawei_driver,
    ) -> None:
        with patch(
            "src.mcp_server.tools.routing_tools.get_driver_for_device",
            new_callable=AsyncMock,
            return_value=mock_huawei_driver,
        ), patch(
            "src.mcp_server.tools.routing_tools.get_ssh_engine",
        ), patch(
            "src.mcp_server.tools.routing_tools.get_credentials",
        ), patch(
            "src.mcp_server.tools.routing_tools.get_vendor_resolver",
        ):
            server = FastMCP("test")
            register_routing_tools(server)
            raw = await server.call_tool(
                "get_bgp_peers", {"device": "10.0.0.1"},
            )
            result = _extract_result(raw)
            assert "bgp_peers" in result

    async def test_get_routing_table_returns_routes(
        self, mock_huawei_driver,
    ) -> None:
        with patch(
            "src.mcp_server.tools.routing_tools.get_driver_for_device",
            new_callable=AsyncMock,
            return_value=mock_huawei_driver,
        ), patch(
            "src.mcp_server.tools.routing_tools.get_ssh_engine",
        ), patch(
            "src.mcp_server.tools.routing_tools.get_credentials",
        ), patch(
            "src.mcp_server.tools.routing_tools.get_vendor_resolver",
        ):
            server = FastMCP("test")
            register_routing_tools(server)
            raw = await server.call_tool(
                "get_routing_table", {"device": "10.0.0.1"},
            )
            result = _extract_result(raw)
            assert "routes" in result

    async def test_get_lag_summary_returns_lags(
        self, mock_huawei_driver,
    ) -> None:
        with patch(
            "src.mcp_server.tools.lag_tools.get_driver_for_device",
            new_callable=AsyncMock,
            return_value=mock_huawei_driver,
        ), patch(
            "src.mcp_server.tools.lag_tools.get_ssh_engine",
        ), patch(
            "src.mcp_server.tools.lag_tools.get_credentials",
        ), patch(
            "src.mcp_server.tools.lag_tools.get_vendor_resolver",
        ):
            server = FastMCP("test")
            register_lag_tools(server)
            raw = await server.call_tool(
                "get_lag_summary", {"device": "10.0.0.1"},
            )
            result = _extract_result(raw)
            assert "lags" in result

    async def test_get_lldp_neighbors_returns_data(
        self, mock_huawei_driver,
    ) -> None:
        with patch(
            "src.mcp_server.tools.l2_tools.get_driver_for_device",
            new_callable=AsyncMock,
            return_value=mock_huawei_driver,
        ), patch(
            "src.mcp_server.tools.l2_tools.get_ssh_engine",
        ), patch(
            "src.mcp_server.tools.l2_tools.get_credentials",
        ), patch(
            "src.mcp_server.tools.l2_tools.get_vendor_resolver",
        ):
            server = FastMCP("test")
            register_l2_tools(server)
            raw = await server.call_tool(
                "get_lldp_neighbors", {"device": "10.0.0.1"},
            )
            result = _extract_result(raw)
            assert "lldp_neighbors" in result

    async def test_get_mac_table_returns_entries(
        self, mock_huawei_driver,
    ) -> None:
        with patch(
            "src.mcp_server.tools.l2_tools.get_driver_for_device",
            new_callable=AsyncMock,
            return_value=mock_huawei_driver,
        ), patch(
            "src.mcp_server.tools.l2_tools.get_ssh_engine",
        ), patch(
            "src.mcp_server.tools.l2_tools.get_credentials",
        ), patch(
            "src.mcp_server.tools.l2_tools.get_vendor_resolver",
        ):
            server = FastMCP("test")
            register_l2_tools(server)
            raw = await server.call_tool(
                "get_mac_table", {"device": "10.0.0.1"},
            )
            result = _extract_result(raw)
            assert "mac_entries" in result

    async def test_get_arp_table_returns_entries(
        self, mock_huawei_driver,
    ) -> None:
        with patch(
            "src.mcp_server.tools.l2_tools.get_driver_for_device",
            new_callable=AsyncMock,
            return_value=mock_huawei_driver,
        ), patch(
            "src.mcp_server.tools.l2_tools.get_ssh_engine",
        ), patch(
            "src.mcp_server.tools.l2_tools.get_credentials",
        ), patch(
            "src.mcp_server.tools.l2_tools.get_vendor_resolver",
        ):
            server = FastMCP("test")
            register_l2_tools(server)
            raw = await server.call_tool(
                "get_arp_table", {"device": "10.0.0.1"},
            )
            result = _extract_result(raw)
            assert "arp_entries" in result

    async def test_get_vpn_instances_returns_data(
        self, mock_huawei_driver,
    ) -> None:
        with patch(
            "src.mcp_server.tools.service_tools.get_driver_for_device",
            new_callable=AsyncMock,
            return_value=mock_huawei_driver,
        ), patch(
            "src.mcp_server.tools.service_tools.get_ssh_engine",
        ), patch(
            "src.mcp_server.tools.service_tools.get_credentials",
        ), patch(
            "src.mcp_server.tools.service_tools.get_vendor_resolver",
        ):
            server = FastMCP("test")
            register_service_tools(server)
            raw = await server.call_tool(
                "get_vpn_instances", {"device": "10.0.0.1"},
            )
            result = _extract_result(raw)
            assert "vpn_instances" in result


class TestMCPToolErrorHandling:
    async def test_error_returns_structured_response(self) -> None:
        failing_driver = AsyncMock()
        failing_driver.get_device_info.side_effect = ConnectionError(
            "Connection refused",
        )
        with patch(
            "src.mcp_server.tools.device_tools.get_driver_for_device",
            new_callable=AsyncMock,
            return_value=failing_driver,
        ), patch(
            "src.mcp_server.tools.device_tools.get_ssh_engine",
        ), patch(
            "src.mcp_server.tools.device_tools.get_credentials",
        ), patch(
            "src.mcp_server.tools.device_tools.get_vendor_resolver",
        ):
            server = FastMCP("test")
            register_device_tools(server)
            raw = await server.call_tool(
                "get_device_info", {"device": "10.0.0.1"},
            )
            result = _extract_result(raw)
            assert result["error"] is True
            assert result["error_type"] == "ConnectionError"
            assert "Connection refused" in result["message"]
            assert result["device"] == "10.0.0.1"

    async def test_unsupported_vendor_error(self) -> None:
        from src.drivers.factory import UnsupportedVendorError

        with patch(
            "src.mcp_server.tools.device_tools.get_driver_for_device",
            new_callable=AsyncMock,
            side_effect=UnsupportedVendorError("juniper"),
        ), patch(
            "src.mcp_server.tools.device_tools.get_ssh_engine",
        ), patch(
            "src.mcp_server.tools.device_tools.get_credentials",
        ), patch(
            "src.mcp_server.tools.device_tools.get_vendor_resolver",
        ):
            server = FastMCP("test")
            register_device_tools(server)
            raw = await server.call_tool(
                "get_device_info",
                {"device": "10.0.0.1", "vendor": "juniper"},
            )
            result = _extract_result(raw)
            assert result["error"] is True
            assert result["error_type"] == "UnsupportedVendorError"

    async def test_timeout_error_handling(self) -> None:
        with patch(
            "src.mcp_server.tools.interface_tools.get_driver_for_device",
            new_callable=AsyncMock,
            side_effect=TimeoutError(),
        ), patch(
            "src.mcp_server.tools.interface_tools.get_ssh_engine",
        ), patch(
            "src.mcp_server.tools.interface_tools.get_credentials",
        ), patch(
            "src.mcp_server.tools.interface_tools.get_vendor_resolver",
        ):
            server = FastMCP("test")
            register_interface_tools(server)
            raw = await server.call_tool(
                "get_interfaces", {"device": "10.0.0.1"},
            )
            result = _extract_result(raw)
            assert result["error"] is True
            assert result["error_type"] == "TimeoutError"


class TestMCPToolParameterSchemas:
    async def test_get_interface_detail_requires_interface(
        self, mcp_server: FastMCP,
    ) -> None:
        tools = await mcp_server.list_tools()
        tool = next(t for t in tools if t.name == "get_interface_detail")
        required = tool.inputSchema.get("required", [])
        assert "device" in required
        assert "interface" in required

    async def test_get_lag_members_requires_lag_id(
        self, mcp_server: FastMCP,
    ) -> None:
        tools = await mcp_server.list_tools()
        tool = next(t for t in tools if t.name == "get_lag_members")
        required = tool.inputSchema.get("required", [])
        assert "device" in required
        assert "lag_id" in required

    async def test_run_command_requires_command(
        self, mcp_server: FastMCP,
    ) -> None:
        tools = await mcp_server.list_tools()
        tool = next(t for t in tools if t.name == "run_command")
        required = tool.inputSchema.get("required", [])
        assert "device" in required
        assert "command" in required

    async def test_ping_requires_target(
        self, mcp_server: FastMCP,
    ) -> None:
        tools = await mcp_server.list_tools()
        tool = next(t for t in tools if t.name == "ping")
        required = tool.inputSchema.get("required", [])
        assert "device" in required
        assert "target" in required

    async def test_vendor_is_optional(
        self, mcp_server: FastMCP,
    ) -> None:
        tools = await mcp_server.list_tools()
        tool = next(t for t in tools if t.name == "get_interfaces")
        required = tool.inputSchema.get("required", [])
        assert "vendor" not in required
