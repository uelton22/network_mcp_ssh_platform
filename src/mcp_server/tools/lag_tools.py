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


def register_lag_tools(mcp: FastMCP) -> None:

    @mcp.tool()
    async def get_lag_summary(
        device: str,
        limit: int | None = None,
        vendor: str | None = None,
        username: str | None = None,
        password: str | None = None,
    ) -> dict:
        """List all LAG/Eth-Trunk groups on a device with member count, mode, and status."""
        try:
            driver = await get_driver_for_device(
                host=device,
                ssh_engine=get_ssh_engine(),
                credentials=get_credentials(username, password),
                vendor=vendor,
                vendor_resolver=get_vendor_resolver(),
            )
            async with driver:
                result = await driver.get_lag_summary()
                items = [lag.model_dump() for lag in result]
                return truncate_output(
                    items, limit=limit, data_key="lags", extra={"device": device},
                )
        except Exception as e:
            return error_response(e, device)

    @mcp.tool()
    async def get_lag_members(
        device: str,
        lag_id: str,
        limit: int | None = None,
        vendor: str | None = None,
        username: str | None = None,
        password: str | None = None,
    ) -> dict:
        """Get members of a specific LAG/Eth-Trunk with their individual status and LACP state."""
        try:
            driver = await get_driver_for_device(
                host=device,
                ssh_engine=get_ssh_engine(),
                credentials=get_credentials(username, password),
                vendor=vendor,
                vendor_resolver=get_vendor_resolver(),
            )
            async with driver:
                result = await driver.get_lag_members(lag_id=lag_id)
                items = [m.model_dump() for m in result]
                return truncate_output(
                    items,
                    limit=limit,
                    data_key="members",
                    extra={"device": device, "lag_id": lag_id},
                )
        except Exception as e:
            return error_response(e, device)
