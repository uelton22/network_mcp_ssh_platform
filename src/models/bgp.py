from __future__ import annotations

from pydantic import Field

from src.models.base import NetworkModel


class BGPPeer(NetworkModel):
    device_id: str
    peer_address: str
    remote_as: int
    state: str
    uptime: str | None = None
    prefixes_received: int | None = None
    prefixes_sent: int | None = None
    address_family: str = "ipv4-unicast"
    description: str | None = None
    is_route_reflector_client: bool = False
    update_source: str | None = None
    # Extended fields
    local_as: int | None = None
    peer_group: str | None = None
    hold_time: int | None = None
    keepalive: int | None = None
    md5_auth: bool = False
    messages_received: int | None = None
    messages_sent: int | None = None
    multihop_ttl: int | None = None


class BGPRoute(NetworkModel):
    prefix: str
    next_hop: str
    local_preference: int | None = None
    med: int | None = None
    as_path: str | None = None
    origin: str | None = None
    community: list[str] = Field(default_factory=list)
    best: bool = False
    status: str | None = None


class BGPInstance(NetworkModel):
    device_id: str
    local_as: int
    router_id: str
    peers: list[BGPPeer] = Field(default_factory=list)
