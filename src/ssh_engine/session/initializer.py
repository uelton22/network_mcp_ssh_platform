from __future__ import annotations

import logging
from typing import Any

logger = logging.getLogger(__name__)

VENDOR_INIT_COMMANDS: dict[str, list[str]] = {
    "huawei": ["screen-length 0 temporary"],
    "datacom": ["paginate false"],
}


class SessionInitializer:
    """Initialize SSH session with vendor-specific commands (disable pager, etc.)."""

    async def initialize(self, conn: Any, vendor: str) -> None:
        commands = VENDOR_INIT_COMMANDS.get(vendor, [])
        if not commands:
            logger.debug("No init commands for vendor '%s'", vendor)
            return

        for cmd in commands:
            try:
                await conn.send_command(cmd, timeout_ops=10.0)
                logger.debug("Init command sent: %s (vendor=%s)", cmd, vendor)
            except Exception:
                logger.warning(
                    "Failed to send init command '%s' for vendor '%s'",
                    cmd,
                    vendor,
                    exc_info=True,
                )
