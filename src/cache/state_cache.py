from __future__ import annotations

import json
import time

import redis.asyncio as redis

DEFAULT_STATE_TTL = 600  # 10 minutes


class StateCache:
    PREFIX = "state"

    def __init__(self, client: redis.Redis, default_ttl: int = DEFAULT_STATE_TTL) -> None:
        self._client = client
        self._default_ttl = default_ttl

    def _key(self, device_id: str) -> str:
        return f"{self.PREFIX}:{device_id}"

    async def get(self, device_id: str) -> dict | None:
        key = self._key(device_id)
        data = await self._client.get(key)
        if data is None:
            return None
        entry = json.loads(data)
        return entry["state"]

    async def set(
        self,
        device_id: str,
        state: dict,
        ttl: int | None = None,
    ) -> None:
        key = self._key(device_id)
        effective_ttl = ttl or self._default_ttl
        entry = {
            "state": state,
            "cached_at": time.time(),
            "device_id": device_id,
        }
        await self._client.setex(
            key, effective_ttl, json.dumps(entry),
        )

    async def invalidate(self, device_id: str) -> bool:
        key = self._key(device_id)
        result = await self._client.delete(key)
        return result > 0

    async def list_cached_devices(self) -> list[str]:
        devices = []
        prefix_len = len(self.PREFIX) + 1
        async for key in self._client.scan_iter(
            match=f"{self.PREFIX}:*", count=100,
        ):
            devices.append(key[prefix_len:])
        return devices

    async def get_ttl(self, device_id: str) -> int:
        key = self._key(device_id)
        return await self._client.ttl(key)
