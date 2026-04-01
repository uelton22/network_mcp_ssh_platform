from __future__ import annotations

import os

import pytest
import redis.asyncio as redis

from src.cache.command_cache import COMMAND_TTL_MAP, CommandCache


@pytest.fixture
async def redis_client():
    url = os.getenv("REDIS_URL", "redis://localhost:6379")
    client = redis.from_url(url, decode_responses=True)
    yield client
    await client.flushdb()
    await client.aclose()


@pytest.fixture
async def cache(redis_client):
    return CommandCache(redis_client)


class TestCommandCache:
    async def test_set_and_get(self, cache):
        await cache.set("device1", "display version", "output-data")
        result = await cache.get("device1", "display version")
        assert result == "output-data"

    async def test_get_miss(self, cache):
        result = await cache.get("device1", "nonexistent")
        assert result is None

    async def test_custom_ttl(self, cache, redis_client):
        await cache.set(
            "device1", "display version", "data", ttl=10,
        )
        key = cache._key("device1", "display version")
        ttl = await redis_client.ttl(key)
        assert 5 <= ttl <= 10

    async def test_command_key_ttl(self, cache, redis_client):
        await cache.set(
            "device1", "show info", "data",
            command_key="device_info",
        )
        key = cache._key("device1", "show info")
        ttl = await redis_client.ttl(key)
        assert ttl > 300

    async def test_invalidate_device(self, cache):
        await cache.set("device1", "cmd1", "data1")
        await cache.set("device1", "cmd2", "data2")
        await cache.set("device2", "cmd1", "data3")
        count = await cache.invalidate_device("device1")
        assert count == 2
        assert await cache.get("device1", "cmd1") is None
        assert await cache.get("device2", "cmd1") == "data3"

    async def test_invalidate_all(self, cache):
        await cache.set("device1", "cmd1", "data1")
        await cache.set("device2", "cmd2", "data2")
        count = await cache.invalidate_all()
        assert count >= 2
        assert await cache.get("device1", "cmd1") is None

    async def test_stats_tracking(self, cache):
        await cache.set("device1", "cmd1", "data1")
        await cache.get("device1", "cmd1")  # hit
        await cache.get("device1", "miss")  # miss
        stats = await cache.stats()
        assert stats["hits"] >= 1
        assert stats["misses"] >= 1

    async def test_ttl_map_has_expected_keys(self):
        expected = [
            "device_info", "interfaces", "routing_table",
            "ospf_neighbors", "bgp_peers",
        ]
        for key in expected:
            assert key in COMMAND_TTL_MAP

    async def test_different_commands_different_keys(self, cache):
        await cache.set("device1", "cmd1", "data1")
        await cache.set("device1", "cmd2", "data2")
        assert await cache.get("device1", "cmd1") == "data1"
        assert await cache.get("device1", "cmd2") == "data2"
