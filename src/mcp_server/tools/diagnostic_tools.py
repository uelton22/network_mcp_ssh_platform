from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from src.drivers.factory import get_driver_for_device
from src.mcp_server.dependencies import (
    error_response,
    get_credentials,
    get_ssh_engine,
    get_vendor_resolver,
)


def register_diagnostic_tools(mcp: FastMCP) -> None:

    @mcp.tool()
    async def ping(
        device: str,
        target: str,
        count: int = 5,
        vendor: str | None = None,
        username: str | None = None,
        password: str | None = None,
    ) -> dict:
        """Execute a ping from a network device to a target IP address."""
        try:
            driver = await get_driver_for_device(
                host=device,
                ssh_engine=get_ssh_engine(),
                credentials=get_credentials(username, password),
                vendor=vendor,
                vendor_resolver=get_vendor_resolver(),
            )
            async with driver:
                cmd = driver._commands.get("ping", count=str(count), destination=target)
                result = await driver.run_command(cmd)
                return {"device": device, "target": target, "output": result.output}
        except Exception as e:
            return error_response(e, device)

    @mcp.tool()
    async def traceroute(
        device: str,
        target: str,
        vendor: str | None = None,
        username: str | None = None,
        password: str | None = None,
    ) -> dict:
        """Execute a traceroute from a network device to a target IP address."""
        try:
            driver = await get_driver_for_device(
                host=device,
                ssh_engine=get_ssh_engine(),
                credentials=get_credentials(username, password),
                vendor=vendor,
                vendor_resolver=get_vendor_resolver(),
            )
            async with driver:
                cmd = driver._commands.get("traceroute", destination=target)
                result = await driver.run_command(cmd)
                return {"device": device, "target": target, "output": result.output}
        except Exception as e:
            return error_response(e, device)
