from __future__ import annotations

import logging

from src.discovery.banner_detector import detect_vendor_by_banner
from src.discovery.command_detector import detect_vendor_by_command
from src.discovery.prompt_detector import detect_vendor_by_prompt
from src.discovery.vendor_cache import VendorCache

logger = logging.getLogger(__name__)


class VendorResolver:
    def __init__(self, cache: VendorCache | None = None) -> None:
        self._cache = cache or VendorCache()

    async def resolve(
        self,
        host: str,
        vendor: str | None = None,
        username: str | None = None,
        password: str | None = None,
    ) -> str:
        """Resolve vendor for a device. Uses explicit vendor if provided, otherwise auto-detects."""
        if vendor:
            return vendor

        cached = await self._cache.get(host)
        if cached:
            logger.debug("Vendor cache hit for %s: %s", host, cached)
            return cached

        detected = await detect_vendor_by_banner(host)
        if detected:
            logger.info("Vendor detected via banner for %s: %s", host, detected)
            await self._cache.set(host, detected)
            return detected

        if not username or not password:
            raise VendorDetectionError(
                f"Cannot detect vendor for {host}: banner inconclusive and no credentials provided"
            )

        detected = await detect_vendor_by_prompt(host, username, password)
        if detected:
            logger.info("Vendor detected via prompt for %s: %s", host, detected)
            await self._cache.set(host, detected)
            return detected

        detected = await detect_vendor_by_command(host, username, password)
        if detected:
            logger.info("Vendor detected via command for %s: %s", host, detected)
            await self._cache.set(host, detected)
            return detected

        raise VendorDetectionError(
            f"Unable to detect vendor for {host} after all detection stages"
        )


class VendorDetectionError(Exception):
    """Raised when vendor cannot be determined."""
