from __future__ import annotations

from src.drivers.huawei.driver import HuaweiDriver

__all__ = ["HuaweiDriver"]

from src.drivers.factory import register_driver

register_driver("huawei", HuaweiDriver)
