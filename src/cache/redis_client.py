from __future__ import annotations

import os

import redis.asyncio as redis

_pool: redis.Redis | None = None


async def get_redis() -> redis.Redis:
    global _pool
    if _pool is None:
        url = os.getenv("REDIS_URL", "redis://localhost:6379")
        _pool = redis.from_url(
            url,
            decode_responses=True,
            max_connections=20,
        )
    return _pool


async def close_redis() -> None:
    global _pool
    if _pool is not None:
        await _pool.aclose()
        _pool = None
