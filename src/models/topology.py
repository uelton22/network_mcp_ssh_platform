from __future__ import annotations

from collections import deque
from datetime import datetime
from typing import Literal

from pydantic import Field

from src.models.base import NetworkModel
from src.models.device import Device


class Link(NetworkModel):
    id: str
    source_device: str
    source_interface: str
    target_device: str
    target_interface: str
    link_type: Literal["physical", "lag", "logical"]
    speed: int | None = None
    status: Literal["up", "down"]
    discovered_via: Literal["lldp", "manual", "cdp"]


class NetworkTopology(NetworkModel):
    devices: list[Device] = Field(default_factory=list)
    links: list[Link] = Field(default_factory=list)
    updated_at: datetime

    def _build_adjacency(self) -> dict[str, list[str]]:
        adj: dict[str, list[str]] = {}
        for device in self.devices:
            adj.setdefault(device.id, [])
        for link in self.links:
            adj.setdefault(link.source_device, []).append(link.target_device)
            adj.setdefault(link.target_device, []).append(link.source_device)
        return adj

    def get_neighbors(self, device_id: str) -> list[str]:
        """Return list of device IDs connected to this device."""
        adj = self._build_adjacency()
        return list(set(adj.get(device_id, [])))

    def get_path(self, source: str, target: str) -> list[str]:
        """Find shortest path between two devices (BFS)."""
        if source == target:
            return [source]

        adj = self._build_adjacency()
        visited: set[str] = {source}
        queue: deque[list[str]] = deque([[source]])

        while queue:
            path = queue.popleft()
            current = path[-1]
            for neighbor in adj.get(current, []):
                if neighbor in visited:
                    continue
                new_path = [*path, neighbor]
                if neighbor == target:
                    return new_path
                visited.add(neighbor)
                queue.append(new_path)

        return []

    def get_connected_component(self, device_id: str) -> list[str]:
        """Return all devices in the same connected component."""
        adj = self._build_adjacency()
        if device_id not in adj:
            return []

        visited: set[str] = set()
        queue: deque[str] = deque([device_id])

        while queue:
            current = queue.popleft()
            if current in visited:
                continue
            visited.add(current)
            for neighbor in adj.get(current, []):
                if neighbor not in visited:
                    queue.append(neighbor)

        return sorted(visited)
