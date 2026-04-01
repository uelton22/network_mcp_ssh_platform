from __future__ import annotations

from typing import Literal

from pydantic import Field

from src.models.base import NetworkModel


class LAGMember(NetworkModel):
    interface_name: str
    oper_status: Literal["up", "down"]
    aggregation_status: Literal["active", "inactive", "standby"]
    lacp_status: str | None = None
    lacp_priority: int | None = None
    lacp_timeout: Literal["short", "long"] | None = None
    weight: int | None = None


class LAG(NetworkModel):
    device_id: str
    lag_id: str
    name: str
    mode: Literal["static", "lacp"]
    admin_status: Literal["up", "down"]
    oper_status: Literal["up", "down"]
    members: list[LAGMember] = Field(default_factory=list)
    min_active_links: int | None = None
    max_active_links: int | None = None
    load_balance: str | None = None
    description: str | None = None
