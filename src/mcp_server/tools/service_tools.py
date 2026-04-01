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


def register_service_tools(mcp: FastMCP) -> None:

    @mcp.tool()
    async def get_vpls_services(
        device: str,
        limit: int | None = None,
        vendor: str | None = None,
        username: str | None = None,
        password: str | None = None,
    ) -> dict:
        """List VPLS services with peers, bridge domain, MTU, signaling, and status."""
        try:
            driver = await get_driver_for_device(
                host=device,
                ssh_engine=get_ssh_engine(),
                credentials=get_credentials(username, password),
                vendor=vendor,
                vendor_resolver=get_vendor_resolver(),
            )
            async with driver:
                result = await driver.get_vpls_services()
                items = [svc.model_dump() for svc in result]
                return truncate_output(
                    items, limit=limit, data_key="vpls_services", extra={"device": device},
                )
        except Exception as e:
            return error_response(e, device)

    @mcp.tool()
    async def get_vpws_services(
        device: str,
        limit: int | None = None,
        vendor: str | None = None,
        username: str | None = None,
        password: str | None = None,
    ) -> dict:
        """List all VPWS/pseudowire services with peer, PW ID, type, and operational status."""
        try:
            driver = await get_driver_for_device(
                host=device,
                ssh_engine=get_ssh_engine(),
                credentials=get_credentials(username, password),
                vendor=vendor,
                vendor_resolver=get_vendor_resolver(),
            )
            async with driver:
                result = await driver.get_vpws_services()
                items = [svc.model_dump() for svc in result]
                return truncate_output(
                    items, limit=limit, data_key="vpws_services", extra={"device": device},
                )
        except Exception as e:
            return error_response(e, device)

    @mcp.tool()
    async def get_vpn_instances(
        device: str,
        limit: int | None = None,
        vendor: str | None = None,
        username: str | None = None,
        password: str | None = None,
    ) -> dict:
        """List all VPN/VRF instances with route distinguisher, route targets, and interfaces."""
        try:
            driver = await get_driver_for_device(
                host=device,
                ssh_engine=get_ssh_engine(),
                credentials=get_credentials(username, password),
                vendor=vendor,
                vendor_resolver=get_vendor_resolver(),
            )
            async with driver:
                result = await driver.get_vpn_instances()
                items = [vpn.model_dump() for vpn in result]
                return truncate_output(
                    items, limit=limit, data_key="vpn_instances", extra={"device": device},
                )
        except Exception as e:
            return error_response(e, device)
