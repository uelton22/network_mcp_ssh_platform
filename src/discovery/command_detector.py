from __future__ import annotations

import asyncio

import asyncssh

from src.discovery.fingerprint_db import VENDOR_PROBE_COMMANDS


async def _run_via_exec(
    conn: asyncssh.SSHClientConnection,
    command: str,
    timeout: float = 5.0,
) -> str | None:
    """Try running command via SSH exec channel (works on Datacom/Linux-based)."""
    try:
        result = await asyncio.wait_for(conn.run(command, check=False), timeout=timeout)
        return result.stdout or ""
    except (TimeoutError, asyncssh.Error):
        return None


async def _run_via_shell(
    conn: asyncssh.SSHClientConnection,
    command: str,
    timeout: float = 5.0,
) -> str | None:
    """Run command via interactive shell (required for Huawei/VRP devices)."""
    try:
        process = await conn.create_process(term_type="xterm")
        await asyncio.sleep(1.0)
        try:
            await asyncio.wait_for(process.stdout.read(4096), timeout=2.0)
        except (TimeoutError, Exception):
            pass
        process.stdin.write(command + "\n")
        await asyncio.sleep(1.5)
        output = ""
        try:
            output = await asyncio.wait_for(process.stdout.read(8192), timeout=timeout)
        except (TimeoutError, Exception):
            pass
        if isinstance(output, bytes):
            output = output.decode("utf-8", errors="ignore")
        process.close()
        return str(output)
    except (asyncssh.Error, OSError):
        return None


async def detect_vendor_by_command(
    host: str,
    username: str,
    password: str,
    port: int = 22,
    timeout: float = 15.0,
) -> str | None:
    """Detect vendor by executing probe commands via SSH exec or interactive shell."""
    try:
        async with asyncssh.connect(
            host,
            port=port,
            username=username,
            password=password,
            known_hosts=None,
            login_timeout=timeout,
        ) as conn:
            for command, keyword, vendor in VENDOR_PROBE_COMMANDS:
                stdout = await _run_via_exec(conn, command)
                if stdout is not None and keyword.lower() in stdout.lower():
                    return vendor

            async with asyncssh.connect(
                host,
                port=port,
                username=username,
                password=password,
                known_hosts=None,
                login_timeout=timeout,
            ) as conn2:
                for command, keyword, vendor in VENDOR_PROBE_COMMANDS:
                    stdout = await _run_via_shell(conn2, command)
                    if stdout and keyword.lower() in stdout.lower():
                        return vendor
    except (TimeoutError, asyncssh.Error, OSError):
        pass
    return None
