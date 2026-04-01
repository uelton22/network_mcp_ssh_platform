from __future__ import annotations

import pytest
from pydantic import ValidationError

from src.models.lag import LAG, LAGMember


def _valid_lag_member_data() -> dict:
    return {
        "interface_name": "GE0/0/1",
        "oper_status": "up",
        "aggregation_status": "active",
    }


def _valid_lag_data() -> dict:
    return {
        "device_id": "router-01",
        "lag_id": "1",
        "name": "Eth-Trunk1",
        "mode": "lacp",
        "admin_status": "up",
        "oper_status": "up",
    }


class TestLAGMember:
    def test_create_member(self):
        member = LAGMember(**_valid_lag_member_data())
        assert member.interface_name == "GE0/0/1"
        assert member.oper_status == "up"
        assert member.aggregation_status == "active"

    def test_lacp_status_optional(self):
        member = LAGMember(**_valid_lag_member_data())
        assert member.lacp_status is None

    def test_lacp_status_set(self):
        data = {**_valid_lag_member_data(), "lacp_status": "selected"}
        member = LAGMember(**data)
        assert member.lacp_status == "selected"

    @pytest.mark.parametrize("status", ["up", "down"])
    def test_valid_oper_status(self, status: str):
        data = {**_valid_lag_member_data(), "oper_status": status}
        member = LAGMember(**data)
        assert member.oper_status == status

    def test_invalid_oper_status_raises(self):
        data = {**_valid_lag_member_data(), "oper_status": "error"}
        with pytest.raises(ValidationError):
            LAGMember(**data)

    @pytest.mark.parametrize("agg_status", ["active", "inactive", "standby"])
    def test_valid_aggregation_status(self, agg_status: str):
        data = {**_valid_lag_member_data(), "aggregation_status": agg_status}
        member = LAGMember(**data)
        assert member.aggregation_status == agg_status

    def test_invalid_aggregation_status_raises(self):
        data = {**_valid_lag_member_data(), "aggregation_status": "error"}
        with pytest.raises(ValidationError):
            LAGMember(**data)


class TestLAG:
    def test_create_lag(self):
        lag = LAG(**_valid_lag_data())
        assert lag.device_id == "router-01"
        assert lag.lag_id == "1"
        assert lag.name == "Eth-Trunk1"
        assert lag.mode == "lacp"

    def test_default_members_empty(self):
        lag = LAG(**_valid_lag_data())
        assert lag.members == []

    def test_lag_with_embedded_members(self):
        members = [
            _valid_lag_member_data(),
            {
                "interface_name": "GE0/0/2",
                "oper_status": "up",
                "aggregation_status": "active",
            },
        ]
        data = {**_valid_lag_data(), "members": members}
        lag = LAG(**data)
        assert len(lag.members) == 2
        assert isinstance(lag.members[0], LAGMember)
        assert lag.members[1].interface_name == "GE0/0/2"

    @pytest.mark.parametrize("mode", ["static", "lacp"])
    def test_valid_mode(self, mode: str):
        data = {**_valid_lag_data(), "mode": mode}
        lag = LAG(**data)
        assert lag.mode == mode

    def test_invalid_mode_raises(self):
        data = {**_valid_lag_data(), "mode": "pagp"}
        with pytest.raises(ValidationError):
            LAG(**data)

    def test_optional_fields_default_none(self):
        lag = LAG(**_valid_lag_data())
        assert lag.min_active_links is None
        assert lag.max_active_links is None
        assert lag.load_balance is None
        assert lag.description is None

    def test_lag_with_all_fields(self):
        data = {
            **_valid_lag_data(),
            "min_active_links": 2,
            "max_active_links": 4,
            "load_balance": "src-dst-ip",
            "description": "Uplink LAG to P-router",
            "members": [_valid_lag_member_data()],
        }
        lag = LAG(**data)
        assert lag.min_active_links == 2
        assert lag.description == "Uplink LAG to P-router"
        assert len(lag.members) == 1

    def test_model_dump_includes_members(self):
        data = {**_valid_lag_data(), "members": [_valid_lag_member_data()]}
        lag = LAG(**data)
        dumped = lag.model_dump()
        assert len(dumped["members"]) == 1
        assert dumped["members"][0]["interface_name"] == "GE0/0/1"
