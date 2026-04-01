from __future__ import annotations

from typing import Literal

from pydantic import Field

from src.models.base import NetworkModel


class MPLSConfig(NetworkModel):
    device_id: str
    lsr_id: str
    enabled: bool = True
    interfaces: list[str] = Field(default_factory=list)


class LDPSession(NetworkModel):
    device_id: str
    peer_address: str
    peer_lsr_id: str
    state: str
    session_type: Literal["basic", "targeted"]
    uptime: str | None = None
    keepalive_timer: int | None = None


class MPLSLSP(NetworkModel):
    device_id: str
    destination: str
    nexthop: str
    in_label: str | None = None
    out_label: str | None = None
    tunnel_id: str | None = None
    lsp_type: Literal["ldp", "rsvp-te", "static"]
    status: str | None = None
