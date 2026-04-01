"""Shared test fixtures and configuration."""

import pytest


@pytest.fixture
def sample_device_ip() -> str:
    return "10.0.0.1"


@pytest.fixture
def sample_huawei_banner() -> str:
    return "SSH-2.0-HUAWEI-1.0"


@pytest.fixture
def sample_datacom_banner() -> str:
    return "SSH-2.0-DCNOS-1.0"
