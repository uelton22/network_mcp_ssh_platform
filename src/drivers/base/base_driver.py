from __future__ import annotations

import logging
from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, Any, ClassVar

from src.drivers.base.command_registry import CommandRegistry
from src.drivers.base.models import CommandResult, ConfigResult

if TYPE_CHECKING:
    from src.models.bgp import BGPPeer, BGPRoute
    from src.models.device import DeviceInfo
    from src.models.interface import Interface, InterfaceCounters, InterfaceDetail
    from src.models.inventory import DeviceInventory
    from src.models.l2 import VLAN, ARPEntry, MACEntry
    from src.models.lag import LAG, LAGMember
    from src.models.lldp import LLDPNeighbor
    from src.models.mpls import LDPSession
    from src.models.routing import OSPFNeighbor, Route
    from src.models.services import VPLSService, VPNInstance, VPWSService
    from src.models.state import DeviceState
    from src.ssh_engine.engine import SSHEngine
    from src.ssh_engine.models import Credentials
    from src.ssh_engine.session import DeviceSession

logger = logging.getLogger(__name__)


class BaseDriver(ABC):
    """Abstract base driver for all vendor implementations.

    Supports session-based connection management via async context manager:

        async with driver:
            result = await driver.get_interfaces()

    The session acquires a single SSH connection on __aenter__ and
    releases it on __aexit__, ensuring exactly one connection per
    driver lifecycle.
    """

    vendor: ClassVar[str] = ""
    platform: ClassVar[str] = ""
    init_commands: ClassVar[list[str]] = []
    config_mode_command: ClassVar[str] = ""
    commit_command: ClassVar[str | None] = None
    exit_config_command: ClassVar[str] = "exit"
    capabilities: ClassVar[dict[str, bool]] = {}

    def __init__(
        self,
        host: str,
        ssh_engine: SSHEngine,
        credentials: Credentials,
        command_registry: CommandRegistry | None = None,
    ) -> None:
        self._host = host
        self._ssh = ssh_engine
        self._credentials = credentials
        self._commands = command_registry or CommandRegistry({})
        self._session: DeviceSession | None = None

    async def __aenter__(self) -> BaseDriver:
        """Acquire a persistent SSH session for this driver."""
        self._session = await self._ssh.create_session(
            host=self._host,
            vendor=self.vendor,
            credentials=self._credentials,
        )
        return self

    async def __aexit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        """Release the SSH session back to the connection pool."""
        if self._session is not None:
            try:
                await self._ssh.release_session(
                    session=self._session,
                    device_id=self._host,
                    vendor=self.vendor,
                )
            except Exception:
                logger.debug("Error releasing session for %s", self._host, exc_info=True)
            finally:
                self._session = None

    async def _execute(self, command_key: str, **kwargs: str) -> str:
        """Execute a registered command and return cleaned output."""
        command = self._commands.get(command_key, **kwargs)

        if self._session is not None:
            result = await self._session.execute(command)
            return result.raw_output

        result = await self._ssh.execute_command(
            host=self._host,
            vendor=self.vendor,
            command=command,
            credentials=self._credentials,
        )
        return result.raw_output

    async def _execute_raw(self, command: str) -> str:
        """Execute a raw CLI command string."""
        if self._session is not None:
            result = await self._session.execute(command)
            return result.raw_output

        result = await self._ssh.execute_command(
            host=self._host,
            vendor=self.vendor,
            command=command,
            credentials=self._credentials,
        )
        return result.raw_output

    async def run_command(self, command: str) -> CommandResult:
        """Execute an arbitrary CLI command."""
        try:
            output = await self._execute_raw(command)
            return CommandResult(command=command, output=output)
        except Exception as e:
            return CommandResult(command=command, output="", success=False, error=str(e))

    async def run_commands(self, commands: list[str]) -> list[CommandResult]:
        """Execute multiple CLI commands sequentially."""
        results = []
        for cmd in commands:
            results.append(await self.run_command(cmd))
        return results

    @abstractmethod
    async def get_device_info(self) -> DeviceInfo: ...

    @abstractmethod
    async def get_interfaces(self) -> list[Interface]: ...

    @abstractmethod
    async def get_interface_detail(self, name: str) -> InterfaceDetail: ...

    @abstractmethod
    async def get_interface_counters(self, name: str) -> InterfaceCounters: ...

    @abstractmethod
    async def get_lag_summary(self) -> list[LAG]: ...

    @abstractmethod
    async def get_lag_members(self, lag_id: str) -> list[LAGMember]: ...

    @abstractmethod
    async def get_ospf_neighbors(self) -> list[OSPFNeighbor]: ...

    @abstractmethod
    async def get_bgp_peers(self) -> list[BGPPeer]: ...

    @abstractmethod
    async def get_bgp_routes(self) -> list[BGPRoute]: ...

    @abstractmethod
    async def get_mpls_ldp_sessions(self) -> list[LDPSession]: ...

    @abstractmethod
    async def get_lldp_neighbors(self) -> list[LLDPNeighbor]: ...

    @abstractmethod
    async def get_routing_table(self, vrf: str = "default") -> list[Route]: ...

    @abstractmethod
    async def get_vpls_services(self) -> list[VPLSService]: ...

    @abstractmethod
    async def get_vpws_services(self) -> list[VPWSService]: ...

    @abstractmethod
    async def get_vpn_instances(self) -> list[VPNInstance]: ...

    @abstractmethod
    async def get_mac_table(self, vlan: int | None = None) -> list[MACEntry]: ...

    @abstractmethod
    async def get_arp_table(self, vrf: str = "default") -> list[ARPEntry]: ...

    @abstractmethod
    async def get_vlan_table(self) -> list[VLAN]: ...

    @abstractmethod
    async def get_running_config(self, section: str | None = None) -> str: ...

    @abstractmethod
    async def get_full_device_state(self) -> DeviceState: ...

    @abstractmethod
    async def get_device_inventory(self) -> DeviceInventory: ...

    async def configure(self, commands: list[str], commit: bool = True) -> ConfigResult:
        """Apply configuration commands. Override in vendor driver."""
        raise NotImplementedError("Configuration not implemented for this driver")
