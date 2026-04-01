from __future__ import annotations

from unittest.mock import AsyncMock, patch

import pytest

from src.discovery.vendor_cache import VendorCache
from src.discovery.vendor_resolver import VendorDetectionError, VendorResolver


@pytest.mark.asyncio
async def test_resolve_explicit_vendor():
    resolver = VendorResolver()
    result = await resolver.resolve("10.0.0.1", vendor="huawei")
    assert result == "huawei"


@pytest.mark.asyncio
async def test_resolve_from_cache():
    cache = VendorCache()
    await cache.set("10.0.0.1", "datacom")
    resolver = VendorResolver(cache=cache)
    result = await resolver.resolve("10.0.0.1")
    assert result == "datacom"


@pytest.mark.asyncio
async def test_resolve_via_banner():
    resolver = VendorResolver()
    with patch(
        "src.discovery.vendor_resolver.detect_vendor_by_banner",
        new_callable=AsyncMock,
        return_value="huawei",
    ):
        result = await resolver.resolve("10.0.0.1")
        assert result == "huawei"


@pytest.mark.asyncio
async def test_resolve_caches_banner_result():
    cache = VendorCache()
    resolver = VendorResolver(cache=cache)
    with patch(
        "src.discovery.vendor_resolver.detect_vendor_by_banner",
        new_callable=AsyncMock,
        return_value="huawei",
    ):
        await resolver.resolve("10.0.0.1")
    assert await cache.get("10.0.0.1") == "huawei"


@pytest.mark.asyncio
async def test_resolve_via_prompt_when_banner_fails():
    resolver = VendorResolver()
    with patch(
        "src.discovery.vendor_resolver.detect_vendor_by_banner",
        new_callable=AsyncMock,
        return_value=None,
    ), patch(
        "src.discovery.vendor_resolver.detect_vendor_by_prompt",
        new_callable=AsyncMock,
        return_value="datacom",
    ):
        result = await resolver.resolve(
            "10.0.0.1", username="admin", password="admin"
        )
        assert result == "datacom"


@pytest.mark.asyncio
async def test_resolve_via_command_when_prompt_fails():
    resolver = VendorResolver()
    with patch(
        "src.discovery.vendor_resolver.detect_vendor_by_banner",
        new_callable=AsyncMock,
        return_value=None,
    ), patch(
        "src.discovery.vendor_resolver.detect_vendor_by_prompt",
        new_callable=AsyncMock,
        return_value=None,
    ), patch(
        "src.discovery.vendor_resolver.detect_vendor_by_command",
        new_callable=AsyncMock,
        return_value="huawei",
    ):
        result = await resolver.resolve(
            "10.0.0.1", username="admin", password="admin"
        )
        assert result == "huawei"


@pytest.mark.asyncio
async def test_resolve_all_stages_fail():
    resolver = VendorResolver()
    with patch(
        "src.discovery.vendor_resolver.detect_vendor_by_banner",
        new_callable=AsyncMock,
        return_value=None,
    ), patch(
        "src.discovery.vendor_resolver.detect_vendor_by_prompt",
        new_callable=AsyncMock,
        return_value=None,
    ), patch(
        "src.discovery.vendor_resolver.detect_vendor_by_command",
        new_callable=AsyncMock,
        return_value=None,
    ), pytest.raises(VendorDetectionError):
        await resolver.resolve(
            "10.0.0.1", username="admin", password="admin"
        )


@pytest.mark.asyncio
async def test_resolve_no_credentials_banner_fails():
    resolver = VendorResolver()
    with patch(
        "src.discovery.vendor_resolver.detect_vendor_by_banner",
        new_callable=AsyncMock,
        return_value=None,
    ), pytest.raises(VendorDetectionError):
        await resolver.resolve("10.0.0.1")
