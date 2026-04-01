from __future__ import annotations

import asyncio

from src.discovery.fingerprint_db import match_banner


async def detect_vendor_by_banner(
    host: str,
    port: int = 22,
    timeout: float = 3.0,
) -> str | None:
    """Detect vendor by reading SSH banner via raw TCP socket. No auth required."""
    try:
        reader, writer = await asyncio.wait_for(
            asyncio.open_connection(host, port),
            timeout=timeout,
        )
        banner_bytes = await asyncio.wait_for(reader.readline(), timeout=timeout)
        writer.close()
        await writer.wait_closed()
        banner = banner_bytes.decode("utf-8", errors="ignore").strip()
        return match_banner(banner)
    except (TimeoutError, ConnectionRefusedError, OSError):
        return None


async def bulk_detect_banners(
    hosts: list[str],
    port: int = 22,
    timeout: float = 3.0,
    concurrency: int = 200,
) -> dict[str, str | None]:
    """Detect vendors for multiple hosts in parallel via banner."""
    semaphore = asyncio.Semaphore(concurrency)
    results: dict[str, str | None] = {}

    async def _detect(host: str) -> None:
        async with semaphore:
            results[host] = await detect_vendor_by_banner(host, port, timeout)

    await asyncio.gather(*[_detect(h) for h in hosts], return_exceptions=True)
    return results
