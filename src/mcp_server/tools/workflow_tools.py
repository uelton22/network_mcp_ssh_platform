from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from src.core.workflow_engine import WorkflowEngine
from src.mcp_server.dependencies import (
    error_response,
    get_credentials,
    get_ssh_engine,
    get_vendor_resolver,
)


def register_workflow_tools(mcp: FastMCP) -> None:

    @mcp.tool()
    async def lag_diagnostics(
        device: str,
        vendor: str | None = None,
        username: str | None = None,
        password: str | None = None,
    ) -> dict:
        """Multi-step LAG diagnostics workflow.
        Automatically:
        1. Collects all LAGs and their members
        2. Identifies LAGs with DOWN members or degraded status
        3. Collects traffic counters for each down member interface
        Returns a consolidated diagnostic report with health summary."""
        try:
            engine = WorkflowEngine(
                ssh_engine=get_ssh_engine(),
                vendor_resolver=get_vendor_resolver(),
                credentials=get_credentials(username, password),
            )
            result = await engine.run_lag_diagnostics(host=device, vendor=vendor)
            return result.to_dict()
        except Exception as e:
            return error_response(e, device)

    @mcp.tool()
    async def bgp_health_check(
        device: str,
        ping_down_peers: bool = True,
        vendor: str | None = None,
        username: str | None = None,
        password: str | None = None,
    ) -> dict:
        """Multi-step BGP health check workflow.
        Automatically:
        1. Collects all BGP peers and their states
        2. Identifies peers NOT in Established state
        3. Pings each non-established peer from the device to verify reachability
        Returns a consolidated health report with diagnosis.
        Set ping_down_peers=False to skip the ping step."""
        try:
            engine = WorkflowEngine(
                ssh_engine=get_ssh_engine(),
                vendor_resolver=get_vendor_resolver(),
                credentials=get_credentials(username, password),
            )
            result = await engine.run_bgp_health_check(
                host=device, vendor=vendor, ping_down_peers=ping_down_peers,
            )
            return result.to_dict()
        except Exception as e:
            return error_response(e, device)

    @mcp.tool()
    async def interface_diagnostics(
        device: str,
        interface: str,
        vendor: str | None = None,
        username: str | None = None,
        password: str | None = None,
    ) -> dict:
        """Multi-step interface diagnostics workflow.
        For a specific interface, automatically collects in parallel:
        1. Interface detail (status, speed, MTU, IP, MAC address)
        2. Traffic counters (errors, discards, in/out packets)
        3. LLDP neighbor on this interface (physical connectivity)
        4. OSPF neighbors using this interface
        Returns a consolidated diagnostic report with health summary and diagnosis."""
        try:
            engine = WorkflowEngine(
                ssh_engine=get_ssh_engine(),
                vendor_resolver=get_vendor_resolver(),
                credentials=get_credentials(username, password),
            )
            result = await engine.run_interface_diagnostics(
                host=device, interface=interface, vendor=vendor,
            )
            return result.to_dict()
        except Exception as e:
            return error_response(e, device)
