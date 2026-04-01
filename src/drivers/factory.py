from __future__ import annotations

from typing import TYPE_CHECKING

from src.drivers.base.base_driver import BaseDriver

if TYPE_CHECKING:
    from src.discovery.vendor_resolver import VendorResolver
    from src.ssh_engine.engine import SSHEngine
    from src.ssh_engine.models import Credentials

DRIVER_REGISTRY: dict[str, type[BaseDriver]] = {}


def register_driver(vendor: str, driver_class: type[BaseDriver]) -> None:
    """Register a vendor driver in the global registry."""
    DRIVER_REGISTRY[vendor.lower()] = driver_class


def get_driver(
    vendor: str,
    host: str,
    ssh_engine: SSHEngine,
    credentials: Credentials,
) -> BaseDriver:
    """Get a driver instance by explicit vendor name."""
    driver_class = DRIVER_REGISTRY.get(vendor.lower())
    if not driver_class:
        supported = ", ".join(sorted(DRIVER_REGISTRY.keys()))
        raise UnsupportedVendorError(
            f"Vendor '{vendor}' is not supported. Supported: {supported}"
        )
    return driver_class(host=host, ssh_engine=ssh_engine, credentials=credentials)


async def get_driver_for_device(
    host: str,
    ssh_engine: SSHEngine,
    credentials: Credentials,
    vendor: str | None = None,
    vendor_resolver: VendorResolver | None = None,
) -> BaseDriver:
    """Get a driver for a device, auto-detecting vendor if needed."""
    if vendor:
        return get_driver(vendor, host, ssh_engine, credentials)

    if not vendor_resolver:
        from src.discovery.vendor_resolver import VendorResolver

        vendor_resolver = VendorResolver()

    resolved_vendor = await vendor_resolver.resolve(
        host=host,
        username=credentials.username,
        password=credentials.password,
    )
    return get_driver(resolved_vendor, host, ssh_engine, credentials)


class UnsupportedVendorError(Exception):
    pass
