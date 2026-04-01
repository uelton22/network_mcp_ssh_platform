from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from src.drivers.factory import get_driver_for_device
from src.mcp_server.dependencies import (
    error_response,
    get_credentials,
    get_ssh_engine,
    get_vendor_resolver,
)


def register_command_tools(mcp: FastMCP) -> None:

    @mcp.tool()
    async def run_command(
        device: str,
        command: str,
        vendor: str | None = None,
        username: str | None = None,
        password: str | None = None,
    ) -> dict:
        """Execute a single CLI command on a device and return the raw output."""
        try:
            driver = await get_driver_for_device(
                host=device,
                ssh_engine=get_ssh_engine(),
                credentials=get_credentials(username, password),
                vendor=vendor,
                vendor_resolver=get_vendor_resolver(),
            )
            async with driver:
                result = await driver.run_command(command)
                return {"device": device, "command": command, "output": result.output}
        except Exception as e:
            return error_response(e, device)

    @mcp.tool()
    async def run_commands(
        device: str,
        commands: list[str],
        vendor: str | None = None,
        username: str | None = None,
        password: str | None = None,
    ) -> dict:
        """Execute multiple CLI commands on a device sequentially and return all outputs."""
        try:
            driver = await get_driver_for_device(
                host=device,
                ssh_engine=get_ssh_engine(),
                credentials=get_credentials(username, password),
                vendor=vendor,
                vendor_resolver=get_vendor_resolver(),
            )
            async with driver:
                results = await driver.run_commands(commands)
                return {
                    "device": device,
                    "results": [
                        {"command": r.command, "output": r.output, "success": r.success}
                        for r in results
                    ],
                }
        except Exception as e:
            return error_response(e, device)

    @mcp.tool()
    async def backup_config(
        device: str,
        vendor: str | None = None,
        username: str | None = None,
        password: str | None = None,
    ) -> dict:
        """Backup the full running configuration of a device."""
        try:
            driver = await get_driver_for_device(
                host=device,
                ssh_engine=get_ssh_engine(),
                credentials=get_credentials(username, password),
                vendor=vendor,
                vendor_resolver=get_vendor_resolver(),
            )
            async with driver:
                config = await driver.get_running_config()
                return {"device": device, "config": config}
        except Exception as e:
            return error_response(e, device)
