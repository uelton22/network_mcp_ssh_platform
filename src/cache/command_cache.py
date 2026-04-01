from __future__ import annotations

import hashlib
import json
import time

import redis.asyncio as redis

DEFAULT_TTL = 300  # 5 minutes
COMMAND_TTL_MAP: dict[str, int] = {
    "device_info": 3600,
    "interfaces": 60,
    "interfaces_brief": 120,
    "routing_table": 120,
    "ospf_neighbors": 60,
    "bgp_peers": 60,
    "arp_table": 120,
    "mac_table": 120,
    "running_config": 3600,
    "lldp_neighbors": 600,
    "vpn_instances": 900,
    "vlan_table": 600,
}


class CommandCache:
    PREFIX = "cmd"

    def __init__(self, client: redis.Redis, default_ttl: int = DEFAULT_TTL) -> None:
        self._client = client
        self._default_ttl = default_ttl

    def _key(self, device_id: str, command: str) -> str:
        cmd_hash = hashlib.sha256(command.encode()).hexdigest()[:16]
        return f"{self.PREFIX}:{device_id}:{cmd_hash}"

    def _ttl_for(self, command_key: str | None) -> int:
        if command_key and command_key in COMMAND_TTL_MAP:
            return COMMAND_TTL_MAP[command_key]
        return self._default_ttl

    async def get(self, device_id: str, command: str) -> str | None:
        key = self._key(device_id, command)
        data = await self._client.get(key)
        if data is not None:
            await self._client.hincrby("cache:stats", "hits", 1)
            entry = json.loads(data)
            return entry["output"]
        await self._client.hincrby("cache:stats", "misses", 1)
        return None

    async def set(
        self,
        device_id: str,
        command: str,
        output: str,
        command_key: str | None = None,
        ttl: int | None = None,
    ) -> None:
        key = self._key(device_id, command)
        effective_ttl = ttl or self._ttl_for(command_key)
        entry = {
            "output": output,
            "cached_at": time.time(),
            "command": command,
        }
        await self._client.setex(key, effective_ttl, json.dumps(entry))

    async def invalidate_device(self, device_id: str) -> int:
        pattern = f"{self.PREFIX}:{device_id}:*"
        count = 0
        async for key in self._client.scan_iter(match=pattern, count=100):
            await self._client.delete(key)
            count += 1
        return count

    async def invalidate_all(self) -> int:
        pattern = f"{self.PREFIX}:*"
        count = 0
        async for key in self._client.scan_iter(match=pattern, count=100):
            await self._client.delete(key)
            count += 1
        return count

    async def stats(self) -> dict:
        raw = await self._client.hgetall("cache:stats")
        return {
            "hits": int(raw.get("hits", 0)),
            "misses": int(raw.get("misses", 0)),
        }
