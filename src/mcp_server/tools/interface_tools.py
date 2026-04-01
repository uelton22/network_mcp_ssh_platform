from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from src.drivers.factory import get_driver_for_device
from src.mcp_server.dependencies import (
    error_response,
    get_credentials,
    get_ssh_engine,
    get_vendor_resolver,
)
from src.mcp_server.output_limiter import truncate_output


def register_interface_tools(mcp: FastMCP) -> None:

    @mcp.tool()
    async def get_interfaces(
        device: str,
        limit: int | None = None,
        vendor: str | None = None,
        username: str | None = None,
        password: str | None = None,
    ) -> dict:
        """List all interfaces on a device with status, speed, IP address, and description."""
        try:
            driver = await get_driver_for_device(
                host=device,
                ssh_engine=get_ssh_engine(),
                credentials=get_credentials(username, password),
                vendor=vendor,
                vendor_resolver=get_vendor_resolver(),
            )
            async with driver:
                result = await driver.get_interfaces()
                items = [iface.model_dump() for iface in result]
                return truncate_output(
                    items, limit=limit, data_key="interfaces", extra={"device": device},
                )
        except Exception as e:
            return error_response(e, device)

    @mcp.tool()
    async def get_interface_detail(
        device: str,
        interface: str,
        vendor: str | None = None,
        username: str | None = None,
        password: str | None = None,
    ) -> dict:
        """Get detailed information for a specific interface including bandwidth and media type."""
        try:
            driver = await get_driver_for_device(
                host=device,
                ssh_engine=get_ssh_engine(),
                credentials=get_credentials(username, password),
                vendor=vendor,
                vendor_resolver=get_vendor_resolver(),
            )
            async with driver:
                result = await driver.get_interface_detail(name=interface)
                return result.model_dump()
        except Exception as e:
            return error_response(e, device)

    @mcp.tool()
    async def get_interface_counters(
        device: str,
        interface: str,
        vendor: str | None = None,
        username: str | None = None,
        password: str | None = None,
    ) -> dict:
        """Get traffic counters for an interface: packets, octets, errors, discards, utilization."""
        try:
            driver = await get_driver_for_device(
                host=device,
                ssh_engine=get_ssh_engine(),
                credentials=get_credentials(username, password),
                vendor=vendor,
                vendor_resolver=get_vendor_resolver(),
            )
            async with driver:
                result = await driver.get_interface_counters(name=interface)
                return result.model_dump()
        except Exception as e:
            return error_response(e, device)
