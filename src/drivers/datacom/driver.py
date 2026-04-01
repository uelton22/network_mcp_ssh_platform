from __future__ import annotations

import asyncio
import logging
import re
from datetime import UTC, datetime
from typing import TYPE_CHECKING

logger = logging.getLogger(__name__)

from src.drivers.base.base_driver import BaseDriver
from src.drivers.base.command_registry import CommandRegistry
from src.drivers.base.models import ConfigResult
from src.drivers.datacom.capabilities import DATACOM_CAPABILITIES
from src.drivers.datacom.commands import DATACOM_COMMANDS
from src.drivers.datacom.parsers import parse_datacom_output
from src.models.bgp import BGPInstance, BGPPeer, BGPRoute
from src.models.device import Device, DeviceInfo, DeviceStatus
from src.models.interface import Interface, InterfaceCounters, InterfaceDetail, InterfaceUtilization
from src.models.inventory import DeviceInventory, InventoryModule, Transceiver
from src.models.l2 import VLAN, ARPEntry, MACEntry
from src.models.lag import LAG, LAGMember
from src.models.lldp import LLDPNeighbor
from src.models.mpls import LDPSession
from src.models.routing import OSPFNeighbor, OSPFProcess, Route
from src.models.services import VPLSService, VPNInstance, VPWSService
from src.models.state import DeviceState

if TYPE_CHECKING:
    from src.ssh_engine.engine import SSHEngine
    from src.ssh_engine.models import Credentials


def _extract_items(parsed: list[dict], collection_key: str | None = None) -> list[dict]:
    if not parsed:
        return []
    data = parsed[0]
    if isinstance(data, dict) and collection_key and collection_key in data:
        result = data[collection_key]
        if isinstance(result, dict):
            return [result]
        if isinstance(result, list):
            return result
        return []
    if isinstance(data, dict):
        return [data]
    if isinstance(data, list):
        return data
    return []


class DatacomDriver(BaseDriver):
    vendor = "datacom"
    platform = "DmOS"
    init_commands = ["paginate false"]  # noqa: RUF012
    config_mode_command = "config"
    commit_command = "commit"
    exit_config_command = "exit"
    capabilities = DATACOM_CAPABILITIES

    def __init__(
        self,
        host: str,
        ssh_engine: SSHEngine,
        credentials: Credentials,
    ) -> None:
        registry = CommandRegistry(DATACOM_COMMANDS)
        super().__init__(host, ssh_engine, credentials, registry)

    # ------------------------------------------------------------------
    # Device
    # ------------------------------------------------------------------

    async def get_device_info(self) -> DeviceInfo:
        platform_output, hostname_output, uptime_output = await asyncio.gather(
            self._execute("device_info"),
            self._execute("device_hostname"),
            self._execute("device_uptime"),
        )

        parsed = parse_datacom_output("device_info", platform_output)
        data = _extract_items(parsed, "device_info") or _extract_items(parsed)

        chassis = next(
            (d for d in data if isinstance(d, dict) and "/" not in str(d.get("chassis_slot", ""))),
            {},
        )
        active = next(
            (d for d in data if isinstance(d, dict) and str(d.get("role", "")).lower() == "active"),
            {},
        )

        model = chassis.get("model", "unknown")
        fw = active.get("firmware_version", chassis.get("firmware_version", "unknown"))
        hostname = self._parse_hostname_line(hostname_output) or model

        # Use raw uptime output (strip whitespace/blank lines)
        uptime = uptime_output.strip() or None

        return DeviceInfo(
            hostname=hostname,
            vendor="datacom",
            platform="DmOS",
            model=model,
            firmware_version=fw,
            uptime=uptime,
        )

    async def get_device_status(self) -> DeviceStatus:
        """Collect and parse CPU, memory and environment status."""
        device_info, cpu_out, mem_out, env_out = await asyncio.gather(
            self.get_device_info(),
            self._execute("cpu_usage"),
            self._execute("memory_usage"),
            self._execute("environment"),
        )

        # CPU: first "active XX%" in global "CPU load information" section
        cpu_usage: float | None = None
        cpu_match = re.search(r"CPU load information.*?\bactive\s+(\d+)%", cpu_out, re.DOTALL)
        if cpu_match:
            cpu_usage = float(cpu_match.group(1))

        # Memory: compute used/total percentage
        memory_usage: float | None = None
        _units = {"GiB": 1024 ** 3, "MiB": 1024 ** 2, "KiB": 1024}
        total_m = re.search(r"\btotal\s+([\d.]+)\s+(GiB|MiB|KiB)\b", mem_out)
        used_m = re.search(r"\bused\s+([\d.]+)\s+(GiB|MiB|KiB)\b", mem_out)
        if total_m and used_m:
            total_b = float(total_m.group(1)) * _units.get(total_m.group(2), 1)
            used_b = float(used_m.group(1)) * _units.get(used_m.group(2), 1)
            if total_b > 0:
                memory_usage = round(used_b / total_b * 100, 1)

        # Environment: temperature (max), fan status, PSU status
        temperature: float | None = None
        fan_status: str | None = None
        power_status: str | None = None

        temp_vals = [float(t) for t in re.findall(r"[\d/]+SENSOR\d+\s*\|[^|]+\|\s*([\d.]+)", env_out)]
        fan_vals = re.findall(r"\d+/FAN\d+/\d+\s*\|\s*\d+\s*\|\s*(NORMAL|ALARM)", env_out, re.IGNORECASE)
        psu_vals = re.findall(r"\d+/PSU\d+\s*\|\s*(OK|FAIL)", env_out, re.IGNORECASE)

        if temp_vals:
            temperature = max(temp_vals)
        if fan_vals:
            fan_status = "normal" if all(s.upper() == "NORMAL" for s in fan_vals) else "warning"
        if psu_vals:
            power_status = "normal" if all(s.upper() == "OK" for s in psu_vals) else "warning"

        return DeviceStatus(
            hostname=device_info.hostname,
            uptime=device_info.uptime,
            cpu_usage=cpu_usage,
            memory_usage=memory_usage,
            temperature=temperature,
            fan_status=fan_status,
            power_status=power_status,
        )

    # ------------------------------------------------------------------
    # Interfaces
    # ------------------------------------------------------------------

    async def get_interfaces(self) -> list[Interface]:
        output = await self._execute("interfaces_brief")
        parsed = parse_datacom_output("interfaces_brief", output)
        items = _extract_items(parsed, "interfaces")
        interfaces: list[Interface] = []
        for item in items:
            if not isinstance(item, dict):
                continue
            link_status = item.get("link_status", item.get("link", "")).lower()
            shutdown = str(item.get("shutdown", "false")).lower()
            admin_status = "down" if shutdown in ("true", "yes") else "up"
            oper_status = "up" if link_status == "up" else "down"
            port_id = item.get("port_id", item.get("name", ""))
            name = self._build_interface_name(port_id, output)
            parent_lag_raw = str(item.get("parent_lag", "-")).strip()
            lag_parent = parent_lag_raw if parent_lag_raw not in ("-", "") else None
            interfaces.append(Interface(
                device_id=self._host,
                name=name,
                vendor_name=name,
                type=self._classify_interface_type(name),
                admin_status=admin_status,
                oper_status=oper_status,
                speed=self._parse_speed(item.get("speed")),
                description=item.get("description"),
                lag_parent=lag_parent,
            ))
        return interfaces

    async def get_interface_detail(self, name: str) -> InterfaceDetail:
        iface_type, iface_id = self._split_interface_name(name)
        output = await self._execute("interface_detail", type=iface_type, id=iface_id)
        parsed = parse_datacom_output("interface_detail", output)
        items = _extract_items(parsed)
        d = items[0] if items else {}
        return InterfaceDetail(
            device_id=self._host,
            name=name,
            vendor_name=name,
            type=self._classify_interface_type(name),
            admin_status=d.get("admin_status", "down"),
            oper_status=d.get("oper_status", "down"),
            speed=self._parse_speed(d.get("speed")),
            mtu=int(d["mtu"]) if d.get("mtu") else None,
            description=d.get("description"),
            mac_address=d.get("mac_address"),
            ipv4_address=d.get("ip_address"),
            ipv4_mask=d.get("ip_mask"),
        )

    async def get_interface_counters(self, name: str) -> InterfaceCounters:
        iface_type, iface_id = self._split_interface_name(name)
        output = await self._execute("interface_counters", type=iface_type, id=iface_id)
        parsed = parse_datacom_output("interface_counters", output)
        items = _extract_items(parsed)
        d = items[0] if items else {}
        return InterfaceCounters(
            device_id=self._host,
            interface_name=name,
            in_octets=int(d.get("in_octets", 0)),
            out_octets=int(d.get("out_octets", 0)),
            in_packets=int(d.get("in_packets", 0)),
            out_packets=int(d.get("out_packets", 0)),
            in_errors=int(d.get("in_errors", 0)),
            out_errors=int(d.get("out_errors", 0)),
            collected_at=datetime.now(tz=UTC),
        )

    async def get_interface_utilization(self) -> list[InterfaceUtilization]:
        """Collect L1/L2 bandwidth utilization for all interfaces."""
        output = await self._execute("interface_utilization")
        parsed = parse_datacom_output("interface_utilization", output)
        items = _extract_items(parsed, "utilization")
        result: list[InterfaceUtilization] = []
        for item in items:
            if not isinstance(item, dict):
                continue
            name = item.get("interface_name", "")
            if not name:
                continue
            result.append(InterfaceUtilization(
                device_id=self._host,
                interface_name=name,
                l1_rx_bps=self._parse_bps(item.get("l1_rx", "0")),
                l1_tx_bps=self._parse_bps(item.get("l1_tx", "0")),
                l2_rx_bps=self._parse_bps(item.get("l2_rx", "0")),
                l2_tx_bps=self._parse_bps(item.get("l2_tx", "0")),
                collected_at=datetime.now(tz=UTC),
            ))
        return result

    # ------------------------------------------------------------------
    # LAG
    # ------------------------------------------------------------------

    async def get_lag_summary(self) -> list[LAG]:
        summary_output, members_output = await asyncio.gather(
            self._execute("lag_summary"),
            self._execute("lag_members"),
        )
        summary_parsed = parse_datacom_output("lag_summary", summary_output)
        summary_items = _extract_items(summary_parsed, "lags")

        members_parsed = parse_datacom_output("lag_members", members_output)
        member_items = _extract_items(members_parsed, "members")

        valid_agg_status = {"active", "inactive", "standby"}
        members_by_lag: dict[str, list[LAGMember]] = {}
        for m in member_items:
            if not isinstance(m, dict):
                continue
            lag_id = str(m.get("lag_id", ""))
            if not lag_id or not lag_id.isdigit():
                continue
            raw_agg = (m.get("aggregation_status") or "active").lower()
            agg_status = raw_agg if raw_agg in valid_agg_status else "active"
            members_by_lag.setdefault(lag_id, []).append(LAGMember(
                interface_name=m.get("interface_name", ""),
                oper_status="up" if m.get("oper_status", "").lower() == "up" else "down",
                aggregation_status=agg_status,
            ))

        lags: list[LAG] = []
        for item in summary_items:
            if not isinstance(item, dict):
                continue
            lag_id = str(item.get("lag_id", ""))
            if not lag_id or not lag_id.isdigit():
                continue
            raw_mode = item.get("mode", "static").lower()
            mode = "lacp" if raw_mode in ("active", "passive") else "static"
            lags.append(LAG(
                device_id=self._host,
                lag_id=lag_id,
                name=item.get("description", f"lag-{lag_id}"),
                mode=mode,
                admin_status="up",
                oper_status="up" if item.get("state", "").lower() == "up" else "down",
                members=members_by_lag.get(lag_id, []),
            ))
        return lags

    async def get_lag_members(self, lag_id: str) -> list[LAGMember]:
        output = await self._execute("lag_members")
        parsed = parse_datacom_output("lag_members", output)
        items = _extract_items(parsed, "members")
        return [
            LAGMember(
                interface_name=item.get("interface_name", ""),
                oper_status="up" if item.get("oper_status", "").lower() == "up" else "down",
                aggregation_status=item.get("aggregation_status", "active"),
            )
            for item in items
            if isinstance(item, dict) and str(item.get("lag_id", "")) == lag_id
        ]

    # ------------------------------------------------------------------
    # OSPF
    # ------------------------------------------------------------------

    async def get_ospf_neighbors(self) -> list[OSPFNeighbor]:
        output = await self._execute("ospf_neighbors")
        parsed = parse_datacom_output("ospf_neighbors", output)
        items = _extract_items(parsed, "neighbors")
        return [
            OSPFNeighbor(
                device_id=self._host,
                neighbor_router_id=item.get("neighbor_id", item.get("router_id", "")),
                neighbor_address=item.get("interface_address", item.get("address", "")),
                state=item.get("state", "Down"),
                priority=self._safe_int(item.get("priority", item.get("pri", 1)), 1),
                interface=item.get("interface_name", item.get("interface", "")),
                area_id=item.get("area_id"),
                uptime=item.get("uptime"),
            )
            for item in items
            if isinstance(item, dict)
            and "." in str(item.get("neighbor_id", item.get("router_id", "")))
        ]

    # ------------------------------------------------------------------
    # BGP
    # ------------------------------------------------------------------

    async def get_bgp_peers(self) -> list[BGPPeer]:
        output = await self._execute("bgp_summary")
        parsed = parse_datacom_output("bgp_summary", output)
        items = _extract_items(parsed, "peers")
        return [
            BGPPeer(
                device_id=self._host,
                peer_address=item.get("neighbor", item.get("peer_address", "")),
                remote_as=self._safe_int(item.get("as", item.get("remote_as", 0)), 0),
                state=item.get("state", item.get("state_pfxrcd", "Idle")),
                uptime=item.get("up_down", item.get("uptime")),
                prefixes_received=self._parse_bgp_prefix_count(
                    item.get("pfx_rcd", item.get("state_pfxrcd"))
                ),
            )
            for item in items
            if isinstance(item, dict)
            and "." in str(item.get("neighbor", item.get("peer_address", "")))
        ]

    async def get_bgp_routes(self) -> list[BGPRoute]:
        output = await self._execute("bgp_routes")
        parsed = parse_datacom_output("bgp_routes", output)
        items = _extract_items(parsed, "routes")
        return [
            BGPRoute(
                prefix=item.get("prefix", item.get("network", "")),
                next_hop=item.get("next_hop", item.get("nexthop", "")),
                as_path=item.get("as_path"),
                origin=item.get("origin"),
                local_preference=int(item["local_pref"]) if item.get("local_pref") else None,
                med=int(item["med"]) if item.get("med") else None,
            )
            for item in items
            if isinstance(item, dict)
        ]

    # ------------------------------------------------------------------
    # MPLS / LDP
    # ------------------------------------------------------------------

    async def get_mpls_ldp_sessions(self) -> list[LDPSession]:
        output = await self._execute("mpls_ldp_neighbors")
        parsed = parse_datacom_output("mpls_ldp_neighbors", output)
        items = _extract_items(parsed, "sessions")
        result: list[LDPSession] = []
        for item in items:
            if not isinstance(item, dict):
                continue
            ldp_id = item.get("ldp_id", "")
            peer_addr = ldp_id.split(":")[0] if ldp_id else item.get("neighbor", "")
            if not peer_addr or not any(c.isdigit() for c in peer_addr):
                continue
            nbr_type = item.get("nbr_type", "basic").lower()
            session_type = "targeted" if "targeted" in nbr_type else "basic"
            result.append(LDPSession(
                device_id=self._host,
                peer_address=peer_addr,
                peer_lsr_id=ldp_id,
                state=item.get("state", "Non-existent"),
                session_type=session_type,
                uptime=None,
            ))
        return result

    # ------------------------------------------------------------------
    # LLDP
    # ------------------------------------------------------------------

    async def get_lldp_neighbors(self) -> list[LLDPNeighbor]:
        output = await self._execute("lldp_neighbors")
        parsed = parse_datacom_output("lldp_neighbors", output)
        items = _extract_items(parsed, "neighbors")
        return [
            LLDPNeighbor(
                device_id=self._host,
                local_interface=item.get("local_interface", ""),
                remote_device=item.get("system_name", item.get("neighbor_device", "")),
                remote_interface=item.get("remote_interface", item.get("port_id", "")),
                remote_chassis_id=item.get("chassis_id"),
                remote_management_ip=None,
            )
            for item in items
            if isinstance(item, dict) and item.get("chassis_id")
        ]

    # ------------------------------------------------------------------
    # Routing
    # ------------------------------------------------------------------

    async def get_routing_table(self, vrf: str = "default") -> list[Route]:
        if vrf != "default":
            output = await self._execute("routing_table_vrf", vrf=vrf)
        else:
            output = await self._execute("routing_table")
        parsed = parse_datacom_output("routing_table", output)
        items = _extract_items(parsed, "routes")
        result: list[Route] = []
        for item in items:
            if not isinstance(item, dict):
                continue
            dest = item.get("destination", item.get("prefix", ""))
            mask = item.get("mask", "")
            if mask and "/" not in dest:
                dest = f"{dest}/{mask}"
            if not dest:
                continue
            result.append(Route(
                device_id=self._host,
                destination=dest,
                next_hop=item.get("next_hop", item.get("nexthop", "")),
                protocol=self._normalize_protocol(
                    item.get("protocol", item.get("code", "static"))
                ),
                preference=int(item["ad"]) if item.get("ad") else None,
                metric=int(item["metric"]) if item.get("metric") else None,
                interface=item.get("interface"),
                vrf=vrf,
            ))
        return result

    # ------------------------------------------------------------------
    # L2VPN — VPLS / VPWS / VPN Instances
    # ------------------------------------------------------------------

    async def get_vpls_services(self) -> list[VPLSService]:
        output = await self._execute("vpls_brief")
        parsed = parse_datacom_output("vpls_brief", output)
        items = _extract_items(parsed, "services")
        return [
            VPLSService(
                device_id=self._host,
                service_name=item.get("vpn_name", item.get("name", "")),
                service_id=(
                    str(v) if (v := item.get("bridge_id", item.get("vsi_id"))) is not None else None
                ),
                signaling=item.get("signaling", "ldp"),
                admin_status="up" if item.get("admin", "").lower() == "up" else "down",
                oper_status="up" if item.get("oper", "").lower() == "up" else "down",
            )
            for item in items
            if isinstance(item, dict)
        ]

    async def get_vpws_services(self) -> list[VPWSService]:
        output = await self._execute("vpws_brief")
        parsed = parse_datacom_output("vpws_brief", output)
        items = _extract_items(parsed, "services")
        result: list[VPWSService] = []
        for item in items:
            if not isinstance(item, dict):
                continue
            try:
                pw_id = int(item.get("pw_id", item.get("vc_id", 0)))
            except (ValueError, TypeError):
                continue
            pw_type_raw = (item.get("pw_type") or "ethernet").lower()
            pw_type = "vlan" if pw_type_raw == "vlan" else "ethernet"
            result.append(VPWSService(
                device_id=self._host,
                service_name=item.get("vpn_name", item.get("name", "")),
                peer_address=item.get("neighbor", item.get("peer_address", "")),
                pw_id=pw_id,
                pw_type=pw_type,
                admin_status="up" if item.get("admin", "").lower() == "up" else "down",
                oper_status="up" if item.get("oper", "").lower() == "up" else "down",
                access_interface=item.get("access_interface", item.get("interface", "")),
            ))
        return result

    async def get_vpn_instances(self) -> list[VPNInstance]:
        output = await self._execute("vpn_instances")

        # Parse "show ip interface vrf all brief" table manually.
        # TTP method="table" cannot distinguish header rows from data rows.
        # Format: VRF-name  Interface-name  Logical-interface  Address  Type  State
        _SKIP = {"VRF-name", "Type", ""}
        vrf_map: dict[str, list[str]] = {}
        in_data = False
        for line in output.splitlines():
            stripped = line.strip()
            if not stripped:
                continue
            if re.match(r"-{10,}", stripped):
                in_data = True
                continue
            if not in_data:
                continue
            # Columns are separated by 2+ spaces
            parts = re.split(r"\s{2,}", stripped)
            if len(parts) < 3:
                continue
            vrf_name = parts[0]
            if vrf_name in _SKIP:
                continue
            logical_iface = parts[2]
            vrf_map.setdefault(vrf_name, [])
            if logical_iface:
                vrf_map[vrf_name].append(logical_iface)

        return [
            VPNInstance(
                device_id=self._host,
                name=name,
                route_distinguisher="",
                import_targets=[],
                export_targets=[],
                interfaces=ifaces,
            )
            for name, ifaces in vrf_map.items()
        ]

    # ------------------------------------------------------------------
    # L2 Tables — MAC / ARP / VLAN
    # ------------------------------------------------------------------

    async def get_mac_table(self, vlan: int | None = None) -> list[MACEntry]:
        if vlan:
            output = await self._execute("mac_table_vlan", vlan=str(vlan))
        else:
            output = await self._execute("mac_table")
        parsed = parse_datacom_output("mac_table", output)
        items = _extract_items(parsed, "entries")
        result: list[MACEntry] = []
        for item in items:
            if not isinstance(item, dict):
                continue
            vlan_raw = item.get("vlan", item.get("vlan_id", "0"))
            try:
                vlan_id = int(str(vlan_raw).split("/")[0]) if vlan_raw else 0
            except (ValueError, TypeError):
                continue
            entry_type = self._normalize_mac_entry_type(item.get("type", "dynamic"))
            result.append(MACEntry(
                device_id=self._host,
                mac_address=item.get("mac_address", item.get("mac", "")),
                vlan_id=vlan_id,
                interface=item.get("interface", item.get("port", "")),
                entry_type=entry_type,
            ))
        return result

    async def get_arp_table(self, vrf: str = "default") -> list[ARPEntry]:
        if vrf != "default":
            output = await self._execute("arp_table_vrf", vrf=vrf)
        else:
            output = await self._execute("arp_table")
        parsed = parse_datacom_output("arp_table", output)
        items = _extract_items(parsed, "entries")
        result: list[ARPEntry] = []
        for item in items:
            if not isinstance(item, dict):
                continue
            ip_addr = item.get("ip_address", "")
            if not ip_addr or not any(c.isdigit() for c in ip_addr):
                continue
            mac = item.get("mac_address", item.get("mac", ""))
            rest = item.get("rest_data", "")
            logical_iface, _phys_iface, entry_type = self._split_arp_rest(rest)
            if not logical_iface:
                logical_iface = item.get("logical_interface", item.get("interface", ""))
            if not entry_type:
                entry_type = item.get("type", "dynamic")
            result.append(ARPEntry(
                device_id=self._host,
                ip_address=ip_addr,
                mac_address=mac,
                interface=logical_iface,
                vrf=item.get("vrf", vrf),
                entry_type=self._normalize_arp_entry_type(entry_type),
            ))
        return result

    async def get_vlan_table(self) -> list[VLAN]:
        output = await self._execute("vlan_config")
        parsed = parse_datacom_output("vlan_config", output)
        items = _extract_items(parsed, "vlans")
        result: list[VLAN] = []
        for item in items:
            if not isinstance(item, dict):
                continue
            try:
                vlan_id = int(item.get("vlan_id", item.get("id", 0)))
            except (ValueError, TypeError):
                continue
            if vlan_id <= 0 or vlan_id > 4094:
                continue
            result.append(VLAN(
                device_id=self._host,
                vlan_id=vlan_id,
                name=item.get("name"),
                description=item.get("description"),
            ))
        return result

    # ------------------------------------------------------------------
    # Inventory
    # ------------------------------------------------------------------

    async def get_device_inventory(self) -> DeviceInventory:
        output = await self._execute("inventory")
        parsed = parse_datacom_output("inventory", output)

        # TTP returns a list with one dict containing all groups
        chassis_items: list[dict] = []
        module_items: list[dict] = []
        transceiver_items: list[dict] = []

        for result_dict in parsed:
            if not isinstance(result_dict, dict):
                continue
            if "chassis" in result_dict:
                raw = result_dict["chassis"]
                chassis_items = [raw] if isinstance(raw, dict) else (raw if isinstance(raw, list) else [])
            if "modules" in result_dict:
                raw = result_dict["modules"]
                module_items = [raw] if isinstance(raw, dict) else (raw if isinstance(raw, list) else [])
            if "transceivers" in result_dict:
                raw = result_dict["transceivers"]
                transceiver_items = [raw] if isinstance(raw, dict) else (raw if isinstance(raw, list) else [])

        chassis_model: str | None = None
        base_mac: str | None = None

        if chassis_items and isinstance(chassis_items[0], dict):
            chassis_model = chassis_items[0].get("chassis_model")

        modules: list[InventoryModule] = []
        fans: list[InventoryModule] = []
        power_supplies: list[InventoryModule] = []

        for m in module_items:
            if not isinstance(m, dict):
                continue
            slot = str(m.get("slot", ""))
            slot_upper = slot.upper()
            if not base_mac and m.get("base_mac"):
                base_mac = m.get("base_mac")
            mod = InventoryModule(
                name=m.get("model", slot),
                model=m.get("model"),
                slot=slot,
                serial_number=m.get("serial_number"),
                part_number=m.get("part_number"),
                status=m.get("status"),
            )
            if "FAN" in slot_upper:
                fans.append(mod)
            elif "PSU" in slot_upper:
                power_supplies.append(mod)
            else:
                modules.append(mod)

        transceivers: list[Transceiver] = []
        for t in transceiver_items:
            if not isinstance(t, dict):
                continue
            iface_type = t.get("iface_type", "").strip().lower().replace(" ", "-")
            iface_id = t.get("iface_id", "")
            iface_name = f"{iface_type}-{iface_id}" if iface_type and iface_id else (iface_id or iface_type)
            presence_raw = str(t.get("presence", "No")).strip().lower()
            transceivers.append(Transceiver(
                device_id=self._host,
                interface_name=iface_name,
                presence=presence_raw == "yes",
                vendor_name=t.get("vendor_name", "").strip() or None,
                serial_number=t.get("serial_number", "").strip() or None,
                part_number=t.get("part_number", "").strip() or None,
            ))

        return DeviceInventory(
            device_id=self._host,
            chassis_model=chassis_model,
            base_mac=base_mac,
            modules=modules,
            transceivers=transceivers,
            fans=fans,
            power_supplies=power_supplies,
        )

    # ------------------------------------------------------------------
    # Config / Full State
    # ------------------------------------------------------------------

    async def get_running_config(self, section: str | None = None) -> str:
        if section:
            return await self._execute("running_config_section", section=section)
        return await self._execute("running_config")

    async def get_full_device_state(self) -> DeviceState:
        results = await asyncio.gather(
            self.get_device_info(),
            self.get_interfaces(),
            self.get_lag_summary(),
            self.get_ospf_neighbors(),
            self.get_bgp_peers(),
            self.get_mpls_ldp_sessions(),
            self.get_lldp_neighbors(),
            self.get_routing_table(),
            self.get_arp_table(),
            self.get_mac_table(),
            self.get_vlan_table(),
            self.get_vpls_services(),
            self.get_vpws_services(),
            self.get_vpn_instances(),
            self.get_device_inventory(),
            return_exceptions=True,
        )

        def _safe(result: object, default: object) -> object:
            if isinstance(result, Exception):
                logger.warning("get_full_device_state: partial failure: %s", result)
                return default
            return result

        (
            device_info,
            interfaces,
            lags,
            ospf_nbrs,
            bgp_peers,
            ldp,
            lldp,
            routes,
            arp,
            mac,
            vlans,
            vpls,
            vpws,
            vpn,
            inventory,
        ) = [
            _safe(results[0], DeviceInfo(hostname=self._host, vendor="datacom", platform="DmOS", model="unknown", firmware_version="unknown")),
            _safe(results[1], []),
            _safe(results[2], []),
            _safe(results[3], []),
            _safe(results[4], []),
            _safe(results[5], []),
            _safe(results[6], []),
            _safe(results[7], []),
            _safe(results[8], []),
            _safe(results[9], []),
            _safe(results[10], []),
            _safe(results[11], []),
            _safe(results[12], []),
            _safe(results[13], []),
            _safe(results[14], DeviceInventory(device_id=self._host)),
        ]
        device = Device(
            id=self._host,
            hostname=device_info.hostname,
            vendor="datacom",
            platform="DmOS",
            model=device_info.model,
            firmware_version=device_info.firmware_version,
            management_ip=self._host,
            uptime=device_info.uptime,
        )
        ospf_proc = OSPFProcess(
            device_id=self._host, process_id=1, router_id="", neighbors=ospf_nbrs,
        ) if ospf_nbrs else None
        bgp_inst = BGPInstance(
            device_id=self._host, local_as=0, router_id="", peers=bgp_peers,
        ) if bgp_peers else None
        return DeviceState(
            device=device,
            interfaces=interfaces,
            lags=lags,
            ospf=ospf_proc,
            bgp=bgp_inst,
            ldp_sessions=ldp,
            lldp_neighbors=lldp,
            routes=routes,
            arp_entries=arp,
            mac_entries=mac,
            vlans=vlans,
            vpls_services=vpls,
            vpws_services=vpws,
            vpn_instances=vpn,
            inventory=inventory,
            collected_at=datetime.now(tz=UTC),
        )

    async def configure(self, commands: list[str], commit: bool = True) -> ConfigResult:
        all_commands = [self.config_mode_command, *commands]
        if commit and self.commit_command:
            all_commands.append(self.commit_command)
        all_commands.append(self.exit_config_command)
        results = await self.run_commands(all_commands)
        output = "\n".join(r.output for r in results)
        success = all(r.success for r in results)
        return ConfigResult(
            success=success,
            commands_sent=commands,
            output=output,
            error=None if success else "One or more commands failed",
            rollback_available=True,
        )

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _safe_int(value: object, default: int) -> int:
        try:
            return int(value)
        except (ValueError, TypeError):
            return default

    @staticmethod
    def _parse_bgp_prefix_count(value: object) -> int | None:
        if value is None:
            return None
        s = str(value)
        if "/" in s:
            part = s.split("/")[-1]
            try:
                return int(part)
            except ValueError:
                return None
        try:
            return int(s)
        except ValueError:
            return None

    @staticmethod
    def _parse_hostname_line(output: str) -> str | None:
        """Extract hostname from 'hostname <name>' in running-config output."""
        for line in output.splitlines():
            stripped = line.strip()
            if stripped.lower().startswith("hostname "):
                parts = stripped.split(None, 1)
                if len(parts) == 2:
                    return parts[1].strip()
        return None

    @staticmethod
    def _parse_bps(raw: str) -> float:
        """Convert bandwidth string like '27.7kbps', '1.3Gbps', '0.0bps' to float bps."""
        if not raw:
            return 0.0
        raw = raw.strip()
        multipliers = {"gbps": 1e9, "mbps": 1e6, "kbps": 1e3, "bps": 1.0}
        raw_lower = raw.lower()
        for suffix, mult in multipliers.items():
            if raw_lower.endswith(suffix):
                try:
                    return float(raw_lower[:-len(suffix)]) * mult
                except ValueError:
                    return 0.0
        try:
            return float(raw)
        except ValueError:
            return 0.0

    @staticmethod
    def _build_interface_name(port_id: str, raw_output: str) -> str:
        """Resolve full interface name from port_id (e.g. '1/1/3') using section headers."""
        if not port_id:
            return port_id
        if any(port_id.lower().startswith(p) for p in (
            "ten-gigabit", "hundred-gigabit", "gigabit", "lag-", "loopback", "mgmt",
        )):
            return port_id
        current_prefix = "ten-gigabit-ethernet"
        for line in raw_output.splitlines():
            line_lower = line.lower()
            if "hundred gigabit ethernet" in line_lower:
                current_prefix = "hundred-gigabit-ethernet"
            elif "ten gigabit ethernet" in line_lower:
                current_prefix = "ten-gigabit-ethernet"
            elif "gigabit ethernet interfaces" in line_lower and "ten" not in line_lower and "hundred" not in line_lower:
                current_prefix = "gigabit-ethernet"
            if port_id in line and "/" in port_id:
                return f"{current_prefix}-{port_id}"
        return f"{current_prefix}-{port_id}"

    @staticmethod
    def _classify_interface_type(name: str) -> str:
        name_lower = name.lower()
        if name_lower.startswith("loopback"):
            return "loopback"
        if name_lower.startswith("l3-") or name_lower.startswith("l3vlan"):
            return "vlanif"
        if name_lower.startswith("lag-") or name_lower.startswith("lag"):
            return "lag"
        if name_lower.startswith("mgmt"):
            return "mgmt"
        if name_lower.startswith(("gigabit-ethernet", "ten-gigabit-ethernet", "hundred-gigabit-ethernet")):
            return "physical"
        if "/" in name_lower and name_lower[0].isdigit():
            return "physical"
        return "physical"

    @staticmethod
    def _parse_speed(raw: str | None) -> int | None:
        if not raw:
            return None
        raw = raw.strip().upper()
        multipliers = {"T": 1_000_000, "G": 1_000, "M": 1, "K": 0}
        for suffix, mult in multipliers.items():
            if raw.endswith(suffix):
                try:
                    return int(float(raw[:-1]) * mult)
                except ValueError:
                    return None
        try:
            return int(raw)
        except ValueError:
            return None

    @staticmethod
    def _split_interface_name(name: str) -> tuple[str, str]:
        prefixes = [
            "hundred-gigabit-ethernet-",
            "ten-gigabit-ethernet-",
            "gigabit-ethernet-",
            "loopback-",
            "mgmt-",
            "lag-",
            "l3-",
        ]
        name_lower = name.lower()
        for prefix in prefixes:
            if name_lower.startswith(prefix):
                return name[:len(prefix) - 1], name[len(prefix):]
        return name, ""

    @staticmethod
    def _split_arp_rest(rest: str) -> tuple[str, str, str]:
        if not rest:
            return ("", "", "")
        parts = rest.rsplit(None, 2)
        if len(parts) >= 3:
            return (parts[0], parts[1], parts[2])
        if len(parts) == 2:
            return (parts[0], "", parts[1])
        return (rest, "", "")

    @staticmethod
    def _normalize_arp_entry_type(raw: str) -> str:
        s = (raw or "").lower()
        if "static" in s:
            return "static"
        if "local" in s:
            return "local"
        return "dynamic"

    @staticmethod
    def _normalize_mac_entry_type(raw: str) -> str:
        s = (raw or "").lower()
        if "static" in s:
            return "static"
        if "blackhole" in s:
            return "blackhole"
        return "dynamic"

    @staticmethod
    def _normalize_protocol(raw: str) -> str:
        s = raw.lower().strip()
        if s.startswith("o"):
            return "ospf"
        if s.startswith("b"):
            return "bgp"
        mapping = {
            "c": "connected", "connected": "connected", "direct": "connected",
            "s": "static", "static": "static",
            "r": "rip", "rip": "rip",
            "l": "connected", "local": "connected",
            "isis": "isis",
        }
        return mapping.get(s, "static")
