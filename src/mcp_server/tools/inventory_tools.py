from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from src.drivers.factory import get_driver_for_device
from src.drivers.datacom.driver import DatacomDriver
from src.mcp_server.dependencies import (
    error_response,
    get_credentials,
    get_ssh_engine,
    get_vendor_resolver,
)
from src.mcp_server.output_limiter import truncate_output


def register_inventory_tools(mcp: FastMCP) -> None:

    @mcp.tool()
    async def get_device_inventory(
        device: str,
        vendor: str | None = None,
        username: str | None = None,
        password: str | None = None,
    ) -> dict:
        """Get hardware inventory: chassis, modules, transceivers (SFPs), FANs and PSUs.
        Returns vendor name, serial number and part number for each transceiver."""
        try:
            driver = await get_driver_for_device(
                host=device,
                ssh_engine=get_ssh_engine(),
                credentials=get_credentials(username, password),
                vendor=vendor,
                vendor_resolver=get_vendor_resolver(),
            )
            async with driver:
                inventory = await driver.get_device_inventory()
                return inventory.model_dump()
        except Exception as e:
            return error_response(e, device)

    @mcp.tool()
    async def get_interface_utilization(
        device: str,
        interface: str | None = None,
        vendor: str | None = None,
        username: str | None = None,
        password: str | None = None,
    ) -> dict:
        """Get L1/L2 bandwidth utilization per interface (Datacom: show interface utilization).
        Returns RX/TX bandwidth in bps for each interface. Optionally filter by interface name."""
        try:
            driver = await get_driver_for_device(
                host=device,
                ssh_engine=get_ssh_engine(),
                credentials=get_credentials(username, password),
                vendor=vendor,
                vendor_resolver=get_vendor_resolver(),
            )
            async with driver:
                if not isinstance(driver, DatacomDriver):
                    return {
                        "device": device,
                        "error": "Interface utilization only available for Datacom devices",
                        "note": "For Huawei, use get_interfaces which includes InUti/OutUti fields",
                    }
                utilization = await driver.get_interface_utilization()
                items = [u.model_dump() for u in utilization]
                if interface:
                    items = [u for u in items if interface.lower() in u["interface_name"].lower()]
                return truncate_output(
                    items,
                    data_key="utilization",
                    extra={"device": device, "interface_filter": interface},
                )
        except Exception as e:
            return error_response(e, device)

    @mcp.tool()
    async def get_device_status(
        device: str,
        vendor: str | None = None,
        username: str | None = None,
        password: str | None = None,
    ) -> dict:
        """Get device operational status: CPU usage (%), memory usage (%), temperature (max °C), fan and PSU status."""
        try:
            driver = await get_driver_for_device(
                host=device,
                ssh_engine=get_ssh_engine(),
                credentials=get_credentials(username, password),
                vendor=vendor,
                vendor_resolver=get_vendor_resolver(),
            )
            async with driver:
                status = await driver.get_device_status()
                return {"device": device, **status.model_dump(exclude_none=False)}
        except Exception as e:
            return error_response(e, device)
