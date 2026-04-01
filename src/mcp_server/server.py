from __future__ import annotations

import asyncio
import atexit
import logging
import os
import signal

import anyio
import uvicorn
from mcp.server.fastmcp import FastMCP
from starlette.requests import Request
from starlette.responses import JSONResponse
from starlette.routing import Route

import src.drivers.datacom
import src.drivers.huawei
from src.mcp_server.auth.middleware import APIKeyAuthMiddleware
from src.mcp_server.auth.settings import get_auth_enabled
from src.mcp_server.dependencies import shutdown_engine
from src.mcp_server.tools.command_tools import register_command_tools
from src.mcp_server.tools.device_tools import register_device_tools
from src.mcp_server.tools.diagnostic_tools import register_diagnostic_tools
from src.mcp_server.tools.discovery_tools import register_discovery_tools
from src.mcp_server.tools.interface_tools import register_interface_tools
from src.mcp_server.tools.inventory_tools import register_inventory_tools
from src.mcp_server.tools.l2_tools import register_l2_tools
from src.mcp_server.tools.lag_tools import register_lag_tools
from src.mcp_server.tools.mpls_tools import register_mpls_tools
from src.mcp_server.tools.routing_tools import register_routing_tools
from src.mcp_server.tools.service_tools import register_service_tools
from src.mcp_server.tools.topology_tools import register_topology_tools
from src.mcp_server.tools.workflow_tools import register_workflow_tools

logger = logging.getLogger(__name__)

MCP_PORT = int(os.getenv("MCP_PORT", "8010"))
MCP_HOST = os.getenv("MCP_HOST", "0.0.0.0")
MCP_TRANSPORT = os.getenv("MCP_TRANSPORT", "sse")

mcp = FastMCP(
    "network-digital-twin",
    host=MCP_HOST,
    port=MCP_PORT,
)

register_device_tools(mcp)
register_interface_tools(mcp)
register_inventory_tools(mcp)
register_lag_tools(mcp)
register_routing_tools(mcp)
register_mpls_tools(mcp)
register_l2_tools(mcp)
register_service_tools(mcp)
register_command_tools(mcp)
register_diagnostic_tools(mcp)
register_discovery_tools(mcp)
register_topology_tools(mcp)
register_workflow_tools(mcp)


async def _health_endpoint(request: Request) -> JSONResponse:
    return JSONResponse({"status": "healthy", "auth_enabled": get_auth_enabled()})


def _build_authenticated_app(transport: str) -> uvicorn.Config:
    """Build the Starlette app with auth middleware injected."""
    if transport == "sse":
        app = mcp.sse_app()
    elif transport == "streamable-http":
        app = mcp.streamable_http_app()
    else:
        raise ValueError(f"Auth middleware only supports SSE and streamable-http, got: {transport}")

    app.add_middleware(APIKeyAuthMiddleware)

    app.routes.insert(0, Route("/health", _health_endpoint, methods=["GET"]))
    app.routes.insert(0, Route("/healthz", _health_endpoint, methods=["GET"]))
    app.routes.insert(0, Route("/ready", _health_endpoint, methods=["GET"]))
    app.routes.insert(0, Route("/readyz", _health_endpoint, methods=["GET"]))

    auth_status = "enabled" if get_auth_enabled() else "disabled"
    logger.info("API key authentication: %s", auth_status)

    return uvicorn.Config(
        app,
        host=MCP_HOST,
        port=MCP_PORT,
        log_level=os.getenv("LOG_LEVEL", "info").lower(),
    )


def _sync_shutdown() -> None:
    """Synchronous shutdown handler for atexit/signal."""
    try:
        loop = asyncio.get_event_loop()
        if loop.is_running():
            loop.create_task(shutdown_engine())
        else:
            loop.run_until_complete(shutdown_engine())
    except Exception:
        pass


def _signal_handler(sig: int, frame: object) -> None:
    logger.info("Signal %s received, initiating shutdown...", sig)
    _sync_shutdown()


atexit.register(_sync_shutdown)
signal.signal(signal.SIGTERM, _signal_handler)


def main() -> None:
    import sys
    transport = sys.argv[1] if len(sys.argv) > 1 else MCP_TRANSPORT
    logger.info("Starting MCP server on %s:%d (transport=%s)", MCP_HOST, MCP_PORT, transport)

    if transport == "stdio":
        mcp.run(transport="stdio")
    else:
        config = _build_authenticated_app(transport)
        server = uvicorn.Server(config)
        anyio.run(server.serve)


if __name__ == "__main__":
    main()
