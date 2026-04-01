from __future__ import annotations

import pytest

from src.discovery.vendor_cache import VendorCache


@pytest.mark.asyncio
async def test_cache_get_miss():
    cache = VendorCache()
    result = await cache.get("10.0.0.1")
    assert result is None


@pytest.mark.asyncio
async def test_cache_set_and_get():
    cache = VendorCache()
    await cache.set("10.0.0.1", "huawei")
    result = await cache.get("10.0.0.1")
    assert result == "huawei"


@pytest.mark.asyncio
async def test_cache_invalidate():
    cache = VendorCache()
    await cache.set("10.0.0.1", "huawei")
    await cache.invalidate("10.0.0.1")
    result = await cache.get("10.0.0.1")
    assert result is None


@pytest.mark.asyncio
async def test_cache_clear():
    cache = VendorCache()
    await cache.set("10.0.0.1", "huawei")
    await cache.set("10.0.0.2", "datacom")
    await cache.clear()
    assert await cache.get("10.0.0.1") is None
    assert await cache.get("10.0.0.2") is None


@pytest.mark.asyncio
async def test_cache_overwrite():
    cache = VendorCache()
    await cache.set("10.0.0.1", "huawei")
    await cache.set("10.0.0.1", "datacom")
    result = await cache.get("10.0.0.1")
    assert result == "datacom"


@pytest.mark.asyncio
async def test_cache_invalidate_nonexistent():
    cache = VendorCache()
    await cache.invalidate("10.0.0.99")


@pytest.mark.asyncio
async def test_cache_multiple_devices():
    cache = VendorCache()
    await cache.set("10.0.0.1", "huawei")
    await cache.set("10.0.0.2", "datacom")
    assert await cache.get("10.0.0.1") == "huawei"
    assert await cache.get("10.0.0.2") == "datacom"
