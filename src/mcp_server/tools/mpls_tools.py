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


def register_mpls_tools(mcp: FastMCP) -> None:

    @mcp.tool()
    async def get_mpls_ldp_sessions(
        device: str,
        limit: int | None = None,
        vendor: str | None = None,
        username: str | None = None,
        password: str | None = None,
    ) -> dict:
        """List all MPLS LDP sessions with peer address, state, session type, and uptime."""
        try:
            driver = await get_driver_for_device(
                host=device,
                ssh_engine=get_ssh_engine(),
                credentials=get_credentials(username, password),
                vendor=vendor,
                vendor_resolver=get_vendor_resolver(),
            )
            async with driver:
                result = await driver.get_mpls_ldp_sessions()
                items = [s.model_dump() for s in result]
                return truncate_output(
                    items, limit=limit, data_key="ldp_sessions", extra={"device": device},
                )
        except Exception as e:
            return error_response(e, device)

