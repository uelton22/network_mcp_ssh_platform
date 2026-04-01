from __future__ import annotations

from pydantic import Field

from src.models.base import NetworkModel


class Transceiver(NetworkModel):
    """Optical transceiver / SFP module installed in an interface."""

    device_id: str
    interface_name: str
    presence: bool = False
    vendor_name: str | None = None
    serial_number: str | None = None
    part_number: str | None = None
    connector_type: str | None = None
    wavelength_nm: int | None = None
    tx_power_dbm: float | None = None
    rx_power_dbm: float | None = None
    tx_bias_ma: float | None = None
    temperature_c: float | None = None


class InventoryModule(NetworkModel):
    name: str
    description: str | None = None
    serial_number: str | None = None
    model: str | None = None
    slot: str | None = None
    hardware_revision: str | None = None
    part_number: str | None = None
    status: str | None = None


class DeviceInventory(NetworkModel):
    device_id: str
    chassis_model: str | None = None
    base_mac: str | None = None
    modules: list[InventoryModule] = Field(default_factory=list)
    transceivers: list[Transceiver] = Field(default_factory=list)
    fans: list[InventoryModule] = Field(default_factory=list)
    power_supplies: list[InventoryModule] = Field(default_factory=list)
