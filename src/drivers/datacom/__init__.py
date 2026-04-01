from __future__ import annotations

from src.drivers.datacom.driver import DatacomDriver

__all__ = ["DatacomDriver"]

from src.drivers.factory import register_driver

register_driver("datacom", DatacomDriver)
