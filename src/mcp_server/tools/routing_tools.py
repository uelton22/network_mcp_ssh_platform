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


def register_routing_tools(mcp: FastMCP) -> None:

    @mcp.tool()
    async def get_ospf_neighbors(
        device: str,
        limit: int | None = None,
        vendor: str | None = None,
        username: str | None = None,
        password: str | None = None,
    ) -> dict:
        """List all OSPF neighbors with state, router ID, interface, area, and dead timer."""
        try:
            driver = await get_driver_for_device(
                host=device,
                ssh_engine=get_ssh_engine(),
                credentials=get_credentials(username, password),
                vendor=vendor,
                vendor_resolver=get_vendor_resolver(),
            )
            async with driver:
                result = await driver.get_ospf_neighbors()
                items = [n.model_dump() for n in result]
                return truncate_output(
                    items, limit=limit, data_key="ospf_neighbors", extra={"device": device},
                )
        except Exception as e:
            return error_response(e, device)

    @mcp.tool()
    async def get_bgp_peers(
        device: str,
        limit: int | None = None,
        vendor: str | None = None,
        username: str | None = None,
        password: str | None = None,
    ) -> dict:
        """List all BGP peers with state, AS number, uptime, and prefix counts."""
        try:
            driver = await get_driver_for_device(
                host=device,
                ssh_engine=get_ssh_engine(),
                credentials=get_credentials(username, password),
                vendor=vendor,
                vendor_resolver=get_vendor_resolver(),
            )
            async with driver:
                result = await driver.get_bgp_peers()
                items = [p.model_dump() for p in result]
                return truncate_output(
                    items, limit=limit, data_key="bgp_peers", extra={"device": device},
                )
        except Exception as e:
            return error_response(e, device)

    @mcp.tool()
    async def get_bgp_routes(
        device: str,
        limit: int | None = None,
        vendor: str | None = None,
        username: str | None = None,
        password: str | None = None,
    ) -> dict:
        """Get BGP routing table with prefixes, next-hops, AS path, communities and best-path flag."""
        try:
            driver = await get_driver_for_device(
                host=device,
                ssh_engine=get_ssh_engine(),
                credentials=get_credentials(username, password),
                vendor=vendor,
                vendor_resolver=get_vendor_resolver(),
            )
            async with driver:
                result = await driver.get_bgp_routes()
                items = [r.model_dump() for r in result]
                return truncate_output(
                    items, limit=limit, data_key="bgp_routes", extra={"device": device},
                )
        except Exception as e:
            return error_response(e, device)

    @mcp.tool()
    async def get_routing_table(
        device: str,
        vrf: str = "default",
        limit: int | None = None,
        vendor: str | None = None,
        username: str | None = None,
        password: str | None = None,
    ) -> dict:
        """Get the routing table for a device, optionally filtered by VRF name."""
        try:
            driver = await get_driver_for_device(
                host=device,
                ssh_engine=get_ssh_engine(),
                credentials=get_credentials(username, password),
                vendor=vendor,
                vendor_resolver=get_vendor_resolver(),
            )
            async with driver:
                result = await driver.get_routing_table(vrf=vrf)
                items = [r.model_dump() for r in result]
                return truncate_output(
                    items,
                    limit=limit,
                    data_key="routes",
                    extra={"device": device, "vrf": vrf},
                )
        except Exception as e:
            return error_response(e, device)
