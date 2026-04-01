from __future__ import annotations

import asyncio

from mcp.server.fastmcp import FastMCP

from src.mcp_server.dependencies import error_response, get_credentials, get_vendor_resolver


def register_discovery_tools(mcp: FastMCP) -> None:

    @mcp.tool()
    async def detect_device_vendor(
        device: str,
        username: str | None = None,
        password: str | None = None,
    ) -> dict:
        """Auto-detect vendor using SSH banner, prompt, and command fingerprinting."""
        try:
            creds = get_credentials(username, password)
            resolver = get_vendor_resolver()
            vendor = await resolver.resolve(
                host=device,
                username=creds.username,
                password=creds.password,
            )
            return {"device": device, "vendor": vendor}
        except Exception as e:
            return error_response(e, device)

    @mcp.tool()
    async def bulk_detect_vendors(
        devices: list[str],
        username: str | None = None,
        password: str | None = None,
    ) -> dict:
        """Auto-detect vendor for multiple devices in parallel."""
        try:
            creds = get_credentials(username, password)
            resolver = get_vendor_resolver()

            async def _detect_one(host: str) -> dict:
                try:
                    vendor = await resolver.resolve(
                        host=host,
                        username=creds.username,
                        password=creds.password,
                    )
                    return {"device": host, "vendor": vendor}
                except Exception as e:
                    return error_response(e, host)

            results = await asyncio.gather(*[_detect_one(d) for d in devices])
            return {"results": list(results)}
        except Exception as e:
            return error_response(e, "bulk-detect")
