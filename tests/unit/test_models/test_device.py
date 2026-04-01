from __future__ import annotations

from datetime import datetime

import pytest
from pydantic import ValidationError

from src.models.device import Device, DeviceInfo, DeviceStatus


def _valid_device_data() -> dict:
    return {
        "id": "router-01",
        "hostname": "PE-CORE-01",
        "vendor": "huawei",
        "platform": "NE40E",
        "model": "NE40E-X8",
        "firmware_version": "V800R021C10",
        "serial_number": "2102350BYN10KB000042",
        "management_ip": "10.0.0.1",
    }


class TestDevice:
    def test_create_valid_device(self):
        device = Device(**_valid_device_data())
        assert device.id == "router-01"
        assert device.hostname == "PE-CORE-01"
        assert device.vendor == "huawei"
        assert device.management_ip == "10.0.0.1"

    def test_create_device_all_fields(self):
        data = {
            **_valid_device_data(),
            "site": "DC-SP-01",
            "role": "pe",
            "cpu_usage": 42.5,
            "memory_usage": 68.3,
            "uptime": "120 days",
            "last_collected": datetime(2026, 3, 6, 10, 0),
            "status": "degraded",
            "tags": {"region": "southeast", "tier": "core"},
        }
        device = Device(**data)
        assert device.site == "DC-SP-01"
        assert device.cpu_usage == 42.5
        assert device.tags == {"region": "southeast", "tier": "core"}

    def test_default_status_is_reachable(self):
        device = Device(**_valid_device_data())
        assert device.status == "reachable"

    def test_default_tags_is_empty_dict(self):
        device = Device(**_valid_device_data())
        assert device.tags == {}

    def test_optional_fields_default_to_none(self):
        device = Device(**_valid_device_data())
        assert device.site is None
        assert device.role is None
        assert device.cpu_usage is None
        assert device.memory_usage is None
        assert device.uptime is None
        assert device.last_collected is None

    @pytest.mark.parametrize("vendor", ["huawei", "datacom"])
    def test_valid_vendors(self, vendor: str):
        data = {**_valid_device_data(), "vendor": vendor}
        device = Device(**data)
        assert device.vendor == vendor

    def test_invalid_vendor_raises(self):
        data = {**_valid_device_data(), "vendor": "cisco"}
        with pytest.raises(ValidationError) as exc_info:
            Device(**data)
        assert "vendor" in str(exc_info.value)

    @pytest.mark.parametrize("status", ["reachable", "unreachable", "degraded"])
    def test_valid_status_literals(self, status: str):
        data = {**_valid_device_data(), "status": status}
        device = Device(**data)
        assert device.status == status

    def test_invalid_status_raises(self):
        data = {**_valid_device_data(), "status": "unknown"}
        with pytest.raises(ValidationError):
            Device(**data)

    def test_missing_required_field_raises(self):
        data = _valid_device_data()
        del data["hostname"]
        with pytest.raises(ValidationError) as exc_info:
            Device(**data)
        assert "hostname" in str(exc_info.value)

    def test_model_dump(self):
        device = Device(**_valid_device_data())
        dumped = device.model_dump()
        assert isinstance(dumped, dict)
        assert dumped["id"] == "router-01"
        assert dumped["vendor"] == "huawei"
        assert dumped["status"] == "reachable"
        assert dumped["tags"] == {}

    def test_model_dump_json(self):
        device = Device(**_valid_device_data())
        json_str = device.model_dump_json()
        assert '"vendor":"huawei"' in json_str or '"vendor": "huawei"' in json_str

    def test_strip_whitespace(self):
        data = {**_valid_device_data(), "hostname": "  PE-CORE-01  "}
        device = Device(**data)
        assert device.hostname == "PE-CORE-01"


class TestDeviceInfo:
    def test_create_device_info(self):
        info = DeviceInfo(
            hostname="PE-CORE-01",
            vendor="huawei",
            platform="NE40E",
            model="NE40E-X8",
            firmware_version="V800R021C10",
            serial_number="2102350BYN10KB000042",
        )
        assert info.hostname == "PE-CORE-01"
        assert info.uptime is None

    def test_device_info_with_uptime(self):
        info = DeviceInfo(
            hostname="PE-CORE-01",
            vendor="huawei",
            platform="NE40E",
            model="NE40E-X8",
            firmware_version="V800R021C10",
            serial_number="2102350BYN10KB000042",
            uptime="365 days, 4 hours",
        )
        assert info.uptime == "365 days, 4 hours"

    def test_device_info_missing_field_raises(self):
        with pytest.raises(ValidationError):
            DeviceInfo(hostname="PE-CORE-01", vendor="huawei")


class TestDeviceStatus:
    def test_create_with_hostname_only(self):
        status = DeviceStatus(hostname="PE-CORE-01")
        assert status.hostname == "PE-CORE-01"
        assert status.cpu_usage is None
        assert status.memory_usage is None
        assert status.temperature is None
        assert status.fan_status is None
        assert status.power_status is None

    def test_create_with_all_fields(self):
        status = DeviceStatus(
            hostname="PE-CORE-01",
            cpu_usage=35.2,
            memory_usage=72.8,
            temperature=45.0,
            fan_status="normal",
            power_status="dual-active",
        )
        assert status.cpu_usage == 35.2
        assert status.fan_status == "normal"

    def test_model_dump(self):
        status = DeviceStatus(hostname="PE-CORE-01", cpu_usage=50.0)
        dumped = status.model_dump()
        assert dumped["cpu_usage"] == 50.0
        assert dumped["memory_usage"] is None
