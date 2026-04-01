from __future__ import annotations

import os

import pytest
import redis.asyncio as redis

from src.cache.state_cache import StateCache


@pytest.fixture
async def redis_client():
    url = os.getenv("REDIS_URL", "redis://localhost:6379")
    client = redis.from_url(url, decode_responses=True)
    yield client
    await client.flushdb()
    await client.aclose()


@pytest.fixture
async def state_cache(redis_client):
    return StateCache(redis_client)


class TestStateCache:
    async def test_set_and_get(self, state_cache):
        state = {"hostname": "router1", "interfaces": []}
        await state_cache.set("device1", state)
        result = await state_cache.get("device1")
        assert result == state

    async def test_get_miss(self, state_cache):
        result = await state_cache.get("nonexistent")
        assert result is None

    async def test_invalidate(self, state_cache):
        await state_cache.set("device1", {"data": True})
        assert await state_cache.invalidate("device1") is True
        assert await state_cache.get("device1") is None

    async def test_invalidate_nonexistent(self, state_cache):
        result = await state_cache.invalidate("nonexistent")
        assert result is False

    async def test_list_cached_devices(self, state_cache):
        await state_cache.set("device1", {"data": 1})
        await state_cache.set("device2", {"data": 2})
        devices = await state_cache.list_cached_devices()
        assert "device1" in devices
        assert "device2" in devices

    async def test_custom_ttl(self, state_cache, redis_client):
        await state_cache.set("device1", {"data": True}, ttl=30)
        ttl = await state_cache.get_ttl("device1")
        assert 25 <= ttl <= 30

    async def test_get_ttl_expired(self, state_cache):
        ttl = await state_cache.get_ttl("nonexistent")
        assert ttl == -2
