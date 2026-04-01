from __future__ import annotations

import asyncio

import asyncssh

from src.discovery.fingerprint_db import match_prompt


async def detect_vendor_by_prompt(
    host: str,
    username: str,
    password: str,
    port: int = 22,
    timeout: float = 10.0,
) -> str | None:
    """Detect vendor by logging in via AsyncSSH and analyzing the prompt."""
    try:
        async with asyncssh.connect(
            host,
            port=port,
            username=username,
            password=password,
            known_hosts=None,
            login_timeout=timeout,
        ) as conn:
            process = await conn.create_process(term_type="xterm")
            await asyncio.sleep(1.5)
            output = ""
            try:
                output = await asyncio.wait_for(
                    process.stdout.read(4096), timeout=3.0
                )
            except (TimeoutError, Exception):
                pass
            if isinstance(output, bytes):
                output = output.decode("utf-8", errors="ignore")
            return match_prompt(str(output))
    except (TimeoutError, asyncssh.Error, OSError):
        return None
