from __future__ import annotations

import asyncio
import logging
import os

from src.discovery.vendor_resolver import VendorResolver
from src.ssh_engine.engine import SSHEngine
from src.ssh_engine.models import Credentials, SSHEngineConfig

logger = logging.getLogger(__name__)

_ssh_engine: SSHEngine | None = None
_vendor_resolver: VendorResolver | None = None


def get_ssh_engine() -> SSHEngine:
    global _ssh_engine
    if _ssh_engine is None:
        _ssh_engine = SSHEngine(SSHEngineConfig())
    return _ssh_engine


def get_vendor_resolver() -> VendorResolver:
    global _vendor_resolver
    if _vendor_resolver is None:
        _vendor_resolver = VendorResolver()
    return _vendor_resolver


def get_credentials(username: str | None = None, password: str | None = None) -> Credentials:
    return Credentials(
        username=username or os.getenv("SSH_USERNAME", "admin"),
        password=password or os.getenv("SSH_PASSWORD", ""),
    )


def error_response(e: Exception, device: str) -> dict:
    return {
        "error": True,
        "error_type": type(e).__name__,
        "message": str(e),
        "device": device,
    }


async def shutdown_engine() -> None:
    """Gracefully shutdown the SSH engine and close all connections."""
    global _ssh_engine
    if _ssh_engine is not None:
        logger.info("Shutting down SSH engine...")
        await _ssh_engine.shutdown()
        _ssh_engine = None
        logger.info("SSH engine shutdown complete")
