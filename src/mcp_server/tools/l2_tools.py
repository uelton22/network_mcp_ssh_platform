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


def register_l2_tools(mcp: FastMCP) -> None:

    @mcp.tool()
    async def get_mac_table(
        device: str,
        vlan: int | None = None,
        limit: int | None = None,
        vendor: str | None = None,
        username: str | None = None,
        password: str | None = None,
    ) -> dict:
        """Get the MAC address table. Optionally filter by VLAN ID. Use 'limit' to cap results."""
        try:
            driver = await get_driver_for_device(
                host=device,
                ssh_engine=get_ssh_engine(),
                credentials=get_credentials(username, password),
                vendor=vendor,
                vendor_resolver=get_vendor_resolver(),
            )
            async with driver:
                result = await driver.get_mac_table(vlan=vlan)
                items = [entry.model_dump() for entry in result]
                return truncate_output(
                    items, limit=limit, data_key="mac_entries", extra={"device": device},
                )
        except Exception as e:
            return error_response(e, device)

    @mcp.tool()
    async def get_arp_table(
        device: str,
        vrf: str = "default",
        limit: int | None = None,
        vendor: str | None = None,
        username: str | None = None,
        password: str | None = None,
    ) -> dict:
        """Get the ARP table with IP-to-MAC mappings. Optionally filter by VRF name."""
        try:
            driver = await get_driver_for_device(
                host=device,
                ssh_engine=get_ssh_engine(),
                credentials=get_credentials(username, password),
                vendor=vendor,
                vendor_resolver=get_vendor_resolver(),
            )
            async with driver:
                result = await driver.get_arp_table(vrf=vrf)
                items = [entry.model_dump() for entry in result]
                return truncate_output(
                    items,
                    limit=limit,
                    data_key="arp_entries",
                    extra={"device": device, "vrf": vrf},
                )
        except Exception as e:
            return error_response(e, device)

    @mcp.tool()
    async def get_vlan_table(
        device: str,
        limit: int | None = None,
        vendor: str | None = None,
        username: str | None = None,
        password: str | None = None,
    ) -> dict:
        """List all VLANs on a device with tagged/untagged interfaces and status."""
        try:
            driver = await get_driver_for_device(
                host=device,
                ssh_engine=get_ssh_engine(),
                credentials=get_credentials(username, password),
                vendor=vendor,
                vendor_resolver=get_vendor_resolver(),
            )
            async with driver:
                result = await driver.get_vlan_table()
                items = [vlan.model_dump() for vlan in result]
                return truncate_output(
                    items, limit=limit, data_key="vlans", extra={"device": device},
                )
        except Exception as e:
            return error_response(e, device)

    @mcp.tool()
    async def get_lldp_neighbors(
        device: str,
        limit: int | None = None,
        vendor: str | None = None,
        username: str | None = None,
        password: str | None = None,
    ) -> dict:
        """List LLDP neighbors with remote device, interface, chassis ID, and capabilities."""
        try:
            driver = await get_driver_for_device(
                host=device,
                ssh_engine=get_ssh_engine(),
                credentials=get_credentials(username, password),
                vendor=vendor,
                vendor_resolver=get_vendor_resolver(),
            )
            async with driver:
                result = await driver.get_lldp_neighbors()
                items = [n.model_dump() for n in result]
                return truncate_output(
                    items, limit=limit, data_key="lldp_neighbors", extra={"device": device},
                )
        except Exception as e:
            return error_response(e, device)
