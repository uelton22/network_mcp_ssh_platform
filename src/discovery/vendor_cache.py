from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from redis.asyncio import Redis


class VendorCache:
    DEFAULT_TTL: int = 86400

    def __init__(self, redis: Redis | None = None, ttl: int = DEFAULT_TTL) -> None:
        self._redis = redis
        self._ttl = ttl
        self._local: dict[str, str] = {}

    async def get(self, device_id: str) -> str | None:
        if self._redis:
            result = await self._redis.get(f"{self.KEY_PREFIX}{device_id}")
            return result.decode() if result else None
        return self._local.get(device_id)

    async def set(self, device_id: str, vendor: str, ttl: int | None = None) -> None:
        effective_ttl = ttl or self._ttl
        if self._redis:
            await self._redis.set(
                f"{self.KEY_PREFIX}{device_id}", vendor, ex=effective_ttl
            )
        else:
            self._local[device_id] = vendor

    async def invalidate(self, device_id: str) -> None:
        if self._redis:
            await self._redis.delete(f"{self.KEY_PREFIX}{device_id}")
        else:
            self._local.pop(device_id, None)

    async def clear(self) -> None:
        if self._redis:
            keys: list[bytes] = []
            async for key in self._redis.scan_iter(f"{self.KEY_PREFIX}*"):
                keys.append(key)
            if keys:
                await self._redis.delete(*keys)
        else:
            self._local.clear()

    KEY_PREFIX: str = "vendor:"
