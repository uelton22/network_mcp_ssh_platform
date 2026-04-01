from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from src.drivers.factory import get_driver_for_device
from src.mcp_server.dependencies import (
    error_response,
    get_credentials,
    get_ssh_engine,
    get_vendor_resolver,
)


def register_device_tools(mcp: FastMCP) -> None:

    @mcp.tool()
    async def get_device_info(
        device: str,
        vendor: str | None = None,
        username: str | None = None,
        password: str | None = None,
    ) -> dict:
        """Retrieve device identification: hostname, model, firmware version, serial, uptime."""
        try:
            driver = await get_driver_for_device(
                host=device,
                ssh_engine=get_ssh_engine(),
                credentials=get_credentials(username, password),
                vendor=vendor,
                vendor_resolver=get_vendor_resolver(),
            )
            async with driver:
                result = await driver.get_device_info()
                return result.model_dump()
        except Exception as e:
            return error_response(e, device)

    @mcp.tool()
    async def get_device_config(
        device: str,
        section: str | None = None,
        vendor: str | None = None,
        username: str | None = None,
        password: str | None = None,
    ) -> dict:
        """Get running configuration of a network device. Optionally filter by section name."""
        try:
            driver = await get_driver_for_device(
                host=device,
                ssh_engine=get_ssh_engine(),
                credentials=get_credentials(username, password),
                vendor=vendor,
                vendor_resolver=get_vendor_resolver(),
            )
            async with driver:
                config = await driver.get_running_config(section=section)
                return {"device": device, "config": config}
        except Exception as e:
            return error_response(e, device)

    @mcp.tool()
    async def get_full_device_state(
        device: str,
        vendor: str | None = None,
        username: str | None = None,
        password: str | None = None,
    ) -> dict:
        """Collect full device state: interfaces, routes, BGP, OSPF, MPLS, LLDP, ARP, MAC, VLANs."""
        try:
            driver = await get_driver_for_device(
                host=device,
                ssh_engine=get_ssh_engine(),
                credentials=get_credentials(username, password),
                vendor=vendor,
                vendor_resolver=get_vendor_resolver(),
            )
            async with driver:
                state = await driver.get_full_device_state()
                return state.model_dump()
        except Exception as e:
            return error_response(e, device)
