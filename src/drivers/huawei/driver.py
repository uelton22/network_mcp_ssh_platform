from __future__ import annotations

import asyncio
import re
from datetime import UTC, datetime
from typing import TYPE_CHECKING

from src.drivers.base.base_driver import BaseDriver
from src.drivers.base.command_registry import CommandRegistry
from src.drivers.base.models import ConfigResult
from src.drivers.huawei.capabilities import HUAWEI_CAPABILITIES
from src.drivers.huawei.commands import HUAWEI_COMMANDS
from src.drivers.huawei.parsers import parse_huawei_output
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
    """Normalize parsed output into a flat list of dicts."""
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


class HuaweiDriver(BaseDriver):
    vendor = "huawei"
    platform = "VRP"
    init_commands = ["screen-length 0 temporary"]  # noqa: RUF012
    config_mode_command = "system-view"
    commit_command = None
    exit_config_command = "return"
    capabilities = HUAWEI_CAPABILITIES

    def __init__(
        self,
        host: str,
        ssh_engine: SSHEngine,
        credentials: Credentials,
    ) -> None:
        registry = CommandRegistry(HUAWEI_COMMANDS)
        super().__init__(host, ssh_engine, credentials, registry)

    # ------------------------------------------------------------------
    # Device
    # ------------------------------------------------------------------

    async def get_device_info(self) -> DeviceInfo:
        version_output, hostname_output = await asyncio.gather(
            self._execute("device_info"),
            self._execute("device_hostname"),
        )

        parsed = parse_huawei_output("device_info", version_output)
        data = _extract_items(parsed, "device_info") or _extract_items(parsed)
        d = (data[0] if data else {}) if isinstance(data, list) else (data if data else {})

        # Extract hostname from "sysname <hostname>" output
        hostname_parsed = parse_huawei_output("device_hostname", hostname_output)
        h = _extract_items(hostname_parsed, "device_hostname") or _extract_items(hostname_parsed)
        hostname = (h[0].get("hostname") if h else None) or d.get("model", "unknown")

        # Extract uptime from "HUAWEI <model> <desc> uptime is <value>"
        model_rest = d.get("model_rest", "")
        uptime = None
        if " uptime is " in model_rest:
            uptime = model_rest.split(" uptime is ", 1)[1].strip()

        return DeviceInfo(
            hostname=hostname,
            vendor="huawei",
            platform="VRP",
            model=d.get("model", "unknown"),
            firmware_version=d.get("version", d.get("firmware_version", "unknown")),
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

        # CPU: "CPU Usage            : 14% Max: 43%"
        cpu_usage: float | None = None
        cpu_match = re.search(r"CPU Usage\s*:\s*(\d+)%", cpu_out)
        if cpu_match:
            cpu_usage = float(cpu_match.group(1))

        # Memory: "Memory Using Percentage Is: 16%"
        memory_usage: float | None = None
        mem_match = re.search(r"Memory Using Percentage Is:\s*(\d+)%", mem_out)
        if mem_match:
            memory_usage = float(mem_match.group(1))

        temperature: float | None = None
        fan_status: str | None = None
        power_status: str | None = None

        if "Error:" not in env_out:
            # display environment works (same format as Datacom)
            temp_vals = [float(t) for t in re.findall(r"[\d/]+SENSOR\d+\s*\|[^|]+\|\s*([\d.]+)", env_out)]
            fan_vals = re.findall(r"\d+/FAN\d+/\d+\s*\|\s*\d+\s*\|\s*(NORMAL|ALARM)", env_out, re.IGNORECASE)
            psu_vals = re.findall(r"\d+/PSU\d+\s*\|\s*(OK|FAIL)", env_out, re.IGNORECASE)
            if temp_vals:
                temperature = max(temp_vals)
            if fan_vals:
                fan_status = "normal" if all(s.upper() == "NORMAL" for s in fan_vals) else "warning"
            if psu_vals:
                power_status = "normal" if all(s.upper() == "OK" for s in psu_vals) else "warning"
        else:
            # Fallback: display fan + display power
            # S6730 display fan: "1  Normal  30%" or "FAN1  Normal" — match any Normal/Abnormal
            # S6730 display power: "PWR1  Absent" / "PWR2  Present"
            fan_out, pwr_out = await asyncio.gather(
                self._execute("fans"),
                self._execute("power_supplies"),
            )
            fan_vals = re.findall(r"\b(Normal|Abnormal)\b", fan_out, re.IGNORECASE)
            pwr_vals = re.findall(r"\b(Present|Absent)\b", pwr_out, re.IGNORECASE)
            if fan_vals:
                fan_status = "normal" if all(s.lower() == "normal" for s in fan_vals) else "warning"
            if pwr_vals:
                power_status = "normal" if all(s.lower() == "present" for s in pwr_vals) else "warning"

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
        parsed = parse_huawei_output("interfaces_brief", output)
        items = _extract_items(parsed, "interfaces")
        interfaces: list[Interface] = []
        for item in items:
            if not isinstance(item, dict):
                continue
            name = item.get("name", "")
            # Detect subinterfaces (e.g. Eth-Trunk29.328 or 100GE3/0/17.344)
            is_subif = "." in name
            parent_iface = name.rsplit(".", 1)[0] if is_subif else None
            sub_vlan: int | None = None
            if is_subif:
                try:
                    sub_vlan = int(name.rsplit(".", 1)[1])
                except (ValueError, IndexError):
                    pass

            phys_raw = item.get("physical_status", "").lower()
            # Huawei marks admin-down with *down
            admin_status = "down" if "*" in phys_raw or "down" in phys_raw else "up"
            oper_status = "up" if item.get("protocol_status", "").lower() == "up" else "down"

            # Extract utilization percentages from brief (InUti/OutUti columns)
            in_uti = self._parse_percent(item.get("in_utilization"))
            out_uti = self._parse_percent(item.get("out_utilization"))

            interfaces.append(Interface(
                device_id=self._host,
                name=name,
                vendor_name=name,
                type=self._classify_interface_type(name),
                admin_status=admin_status,
                oper_status=oper_status,
                speed=self._parse_speed(item.get("speed")),
                description=item.get("description"),
                vlan_id=sub_vlan,
                is_subinterface=is_subif,
                parent_interface=parent_iface,
                in_utilization_percent=in_uti,
                out_utilization_percent=out_uti,
            ))
        return interfaces

    async def get_interface_detail(self, name: str) -> InterfaceDetail:
        output = await self._execute("interface_detail", interface=name)
        parsed = parse_huawei_output("interface_detail", output)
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
        output = await self._execute("interface_counters", interface=name)
        parsed = parse_huawei_output("interface_counters", output)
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

    # ------------------------------------------------------------------
    # LAG / Eth-Trunk
    # ------------------------------------------------------------------

    async def get_lag_summary(self) -> list[LAG]:
        output = await self._execute("lag_summary")
        parsed = parse_huawei_output("lag_summary", output)
        items = _extract_items(parsed, "lags")
        lags: list[LAG] = []
        for item in items:
            if not isinstance(item, dict):
                continue
            members = [
                LAGMember(
                    interface_name=m.get("interface_name", ""),
                    oper_status="up" if m.get("status", "").lower() == "up" else "down",
                    aggregation_status=m.get("aggregation_status", "active"),
                )
                for m in item.get("members", [])
                if isinstance(m, dict)
            ]
            lags.append(LAG(
                device_id=self._host,
                lag_id=item.get("lag_id", item.get("trunk_id", "")),
                name=item.get("name", item.get("lag_id", "")),
                mode=item.get("mode", "static"),
                admin_status="up",
                oper_status="up" if item.get("status", "").lower() == "up" else "down",
                members=members,
            ))
        return lags

    async def get_lag_members(self, lag_id: str) -> list[LAGMember]:
        output = await self._execute("lag_detail", trunk_id=lag_id)
        parsed = parse_huawei_output("lag_detail", output)
        items = _extract_items(parsed, "members")
        return [
            LAGMember(
                interface_name=item.get("interface_name", ""),
                oper_status="up" if item.get("status", "").lower() == "up" else "down",
                aggregation_status=item.get("aggregation_status", "active"),
            )
            for item in items
            if isinstance(item, dict)
        ]

    # ------------------------------------------------------------------
    # OSPF
    # ------------------------------------------------------------------

    async def get_ospf_neighbors(self) -> list[OSPFNeighbor]:
        output = await self._execute("ospf_neighbors")
        parsed = parse_huawei_output("ospf_neighbors", output)
        items = _extract_items(parsed, "neighbors")
        return [
            OSPFNeighbor(
                device_id=self._host,
                neighbor_router_id=item.get("router_id", ""),
                neighbor_address=item.get("neighbor_address", item.get("address", "")),
                state=item.get("state", "Down"),
                priority=int(item.get("priority", 1)),
                interface=item.get("interface", ""),
                area_id=item.get("area_id"),
            )
            for item in items
            if isinstance(item, dict)
        ]

    # ------------------------------------------------------------------
    # BGP
    # ------------------------------------------------------------------

    async def get_bgp_peers(self) -> list[BGPPeer]:
        output = await self._execute("bgp_peers")
        parsed = parse_huawei_output("bgp_peers", output)
        items = _extract_items(parsed, "peers")
        return [
            BGPPeer(
                device_id=self._host,
                peer_address=item.get("peer_address", item.get("peer", "")),
                remote_as=int(item.get("remote_as", item.get("as", 0))),
                state=item.get("state", "Idle"),
                uptime=item.get("uptime"),
                prefixes_received=(
                    int(item["prefixes_received"]) if item.get("prefixes_received") else None
                ),
            )
            for item in items
            if isinstance(item, dict)
        ]

    async def get_bgp_routes(self) -> list[BGPRoute]:
        output = await self._execute("bgp_routes")
        parsed = parse_huawei_output("bgp_routes", output)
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
        output = await self._execute("mpls_ldp_session")
        parsed = parse_huawei_output("mpls_ldp_session", output)
        items = _extract_items(parsed, "sessions")
        return [
            LDPSession(
                device_id=self._host,
                peer_address=item.get("peer_address", item.get("peer", "")),
                peer_lsr_id=item.get("peer_lsr_id", item.get("lsr_id", "")),
                state=item.get("state", "Non-existent"),
                session_type=item.get("session_type", "basic"),
                uptime=item.get("uptime"),
            )
            for item in items
            if isinstance(item, dict)
        ]



    # ------------------------------------------------------------------
    # LLDP
    # ------------------------------------------------------------------

    async def get_lldp_neighbors(self) -> list[LLDPNeighbor]:
        output = await self._execute("lldp_neighbors")
        parsed = parse_huawei_output("lldp_neighbors", output)
        items = _extract_items(parsed, "neighbors")
        return [
            LLDPNeighbor(
                device_id=self._host,
                local_interface=item.get("local_interface", ""),
                remote_device=item.get("remote_device", item.get("system_name", "")),
                remote_interface=item.get("remote_interface", item.get("port_id", "")),
                remote_chassis_id=item.get("chassis_id"),
                remote_management_ip=item.get("management_ip"),
            )
            for item in items
            if isinstance(item, dict)
        ]

    # ------------------------------------------------------------------
    # Routing
    # ------------------------------------------------------------------

    async def get_routing_table(self, vrf: str = "default") -> list[Route]:
        if vrf != "default":
            output = await self._execute("routing_table_vrf", vrf=vrf)
        else:
            output = await self._execute("routing_table")
        parsed = parse_huawei_output("routing_table", output)
        items = _extract_items(parsed, "routes")
        return [
            Route(
                device_id=self._host,
                destination=item.get("destination", item.get("prefix", "")),
                next_hop=item.get("next_hop", item.get("nexthop", "")),
                protocol=self._normalize_protocol(item.get("protocol", "static")),
                preference=int(item["preference"]) if item.get("preference") else None,
                metric=int(item["metric"]) if item.get("metric") else None,
                interface=item.get("interface"),
                vrf=vrf,
            )
            for item in items
            if isinstance(item, dict)
        ]

    # ------------------------------------------------------------------
    # L2VPN — VPLS / VPWS / VPN Instances
    # ------------------------------------------------------------------

    async def get_vpls_services(self) -> list[VPLSService]:
        output = await self._execute("vpls_vsi")
        parsed = parse_huawei_output("vpls_vsi", output)
        items = _extract_items(parsed, "services")
        return [
            VPLSService(
                device_id=self._host,
                service_name=item.get("vsi_name", item.get("name", "")),
                service_id=item.get("vsi_id"),
                signaling=item.get("pw_type", item.get("signaling", "ldp")),
                admin_status="up" if item.get("state", "").lower() == "up" else "down",
                oper_status="up" if item.get("state", "").lower() == "up" else "down",
            )
            for item in items
            if isinstance(item, dict)
        ]

    async def get_vpws_services(self) -> list[VPWSService]:
        output = await self._execute("vpws_l2vc_brief")
        parsed = parse_huawei_output("vpws_l2vc_brief", output)
        items = _extract_items(parsed, "services")
        result: list[VPWSService] = []
        for item in items:
            if not isinstance(item, dict):
                continue
            try:
                pw_id = int(item.get("pw_id", item.get("vc_id", 0)))
            except (ValueError, TypeError):
                continue
            pw_type_raw = (item.get("type") or "ethernet").lower()
            pw_type = "vlan" if pw_type_raw == "vlan" else "ethernet"
            result.append(VPWSService(
                device_id=self._host,
                service_name=item.get("name", ""),
                peer_address=item.get("peer", item.get("peer_address", "")),
                pw_id=pw_id,
                pw_type=pw_type,
                admin_status="up" if item.get("state", "").lower() == "up" else "down",
                oper_status="up" if item.get("state", "").lower() == "up" else "down",
                access_interface=item.get("interface", item.get("access_interface", "")),
            ))
        return result

    async def get_vpn_instances(self) -> list[VPNInstance]:
        # Use verbose command to get RD, RT and interface details
        output = await self._execute("vpn_instance_detail")

        # Parse "display ip vpn-instance verbose" with Python — TTP cannot handle
        # multi-line interfaces and multi-line RT continuation lines.
        instances: list[VPNInstance] = []

        # Split into per-VPN blocks on the instance header line
        blocks = re.split(r"\n(?= VPN-Instance Name and ID\s*:)", output)

        for block in blocks:
            name_m = re.search(r"VPN-Instance Name and ID\s*:\s*(.+?),\s*\d+", block)
            if not name_m:
                continue
            name = name_m.group(1).strip()

            # Interfaces: multi-line, comma-separated; ends at next 1-space section
            interfaces: list[str] = []
            iface_m = re.search(r"Interfaces\s*:\s*(.*?)(?=\n [A-Z]|\Z)", block, re.DOTALL)
            if iface_m:
                for part in re.split(r"[,\n]", iface_m.group(1)):
                    part = part.strip()
                    if part:
                        interfaces.append(part)

            # Use IPv4 address family block for RD and targets
            ipv4_m = re.search(r"Address family ipv4\n(.*?)(?=\n Address family|\Z)", block, re.DOTALL)
            ipv4_block = ipv4_m.group(1) if ipv4_m else block

            rd = ""
            rd_m = re.search(r"Route Distinguisher\s*:\s*(\S+)", ipv4_block)
            if rd_m:
                rd = rd_m.group(1)

            # Export/Import targets — may span multiple continuation lines.
            # Filter tokens by ":" to keep only RT values (e.g. 61621:30020).
            export_targets: list[str] = []
            exp_m = re.search(
                r"Export VPN Targets\s*:(.+?)(?=\n\s+(?:Import|EVPN|Label|Per-Instance|Export Route|Log)\s|\Z)",
                ipv4_block, re.DOTALL,
            )
            if exp_m:
                export_targets = [t for t in exp_m.group(1).split() if ":" in t]

            import_targets: list[str] = []
            imp_m = re.search(
                r"Import VPN Targets\s*:(.+?)(?=\n\s+(?:EVPN|Label|Per-Instance|Export Route|Log)\s|\Z)",
                ipv4_block, re.DOTALL,
            )
            if imp_m:
                import_targets = [t for t in imp_m.group(1).split() if ":" in t]

            instances.append(VPNInstance(
                device_id=self._host,
                name=name,
                route_distinguisher=rd,
                import_targets=import_targets,
                export_targets=export_targets,
                interfaces=interfaces,
            ))

        return instances

    # ------------------------------------------------------------------
    # L2 Tables — MAC / ARP / VLAN
    # ------------------------------------------------------------------

    async def get_mac_table(self, vlan: int | None = None) -> list[MACEntry]:
        if vlan:
            output = await self._execute("mac_table_vlan", vlan=str(vlan))
        else:
            output = await self._execute("mac_table")
        parsed = parse_huawei_output("mac_table", output)
        items = _extract_items(parsed, "entries")
        result: list[MACEntry] = []
        for item in items:
            if not isinstance(item, dict):
                continue
            vlan_raw = item.get("vlan_id", item.get("vlan", "0"))
            try:
                vlan_id = int(str(vlan_raw).split("/")[0]) if vlan_raw else 0
            except (ValueError, TypeError):
                continue
            entry_type = self._normalize_mac_entry_type(
                item.get("type", "dynamic")
            )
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
        parsed = parse_huawei_output("arp_table", output)
        items = _extract_items(parsed, "entries")
        return [
            ARPEntry(
                device_id=self._host,
                ip_address=item.get("ip_address", item.get("ip", "")),
                mac_address=item.get("mac_address", item.get("mac", "")),
                interface=item.get("interface", ""),
                vrf=vrf,
                entry_type=self._normalize_arp_entry_type(item.get("type", "dynamic")),
            )
            for item in items
            if isinstance(item, dict)
        ]

    async def get_vlan_table(self) -> list[VLAN]:
        output = await self._execute("vlan_table")
        parsed = parse_huawei_output("vlan_table", output)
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
    # Config / Inventory / Full State
    # ------------------------------------------------------------------

    async def get_running_config(self, section: str | None = None) -> str:
        if section:
            return await self._execute("running_config_section", section=section)
        return await self._execute("running_config")

    async def get_device_inventory(self) -> DeviceInventory:
        """Return inventory from display version (chassis model) + display device (slots)."""
        version_output, slots_output = await asyncio.gather(
            self._execute("device_info"),
            self._execute("device_status"),
        )

        # Chassis model from display version
        parsed = parse_huawei_output("device_info", version_output)
        data = _extract_items(parsed, "device_info") or _extract_items(parsed)
        d = (data[0] if data else {}) if isinstance(data, list) else (data if data else {})
        chassis_model = d.get("model") or None

        # Modules from display device table
        # Expected header: Slot  Sub  Type  Online  Power  Register  Status  Role
        # FAN/PWR rows use Type column for presence ("Present"/"Absent"), Status = "NA"
        modules: list[InventoryModule] = []
        fans: list[InventoryModule] = []
        power_supplies: list[InventoryModule] = []
        in_table = False
        for line in slots_output.splitlines():
            stripped = line.strip()
            if not stripped:
                continue
            if stripped.startswith("---"):
                in_table = True
                continue
            if not in_table:
                continue
            parts = stripped.split()
            # Need at least: Slot Sub Type Online Power Register Status
            if len(parts) < 7:
                continue
            slot, board_type, status = parts[0], parts[2], parts[6]
            if board_type in ("---", "Type") or slot in ("---", "Slot"):
                continue
            slot_upper = slot.upper()
            if "FAN" in slot_upper:
                fans.append(InventoryModule(
                    name=slot,
                    slot=slot,
                    status=board_type if board_type != "-" else None,
                ))
            elif "PWR" in slot_upper:
                power_supplies.append(InventoryModule(
                    name=slot,
                    slot=slot,
                    status=board_type if board_type != "-" else None,
                ))
            elif board_type and board_type != "-":
                modules.append(InventoryModule(
                    name=board_type,
                    model=board_type,
                    slot=slot,
                    status=status if status != "NA" else None,
                ))

        return DeviceInventory(
            device_id=self._host,
            chassis_model=chassis_model,
            modules=modules,
            fans=fans,
            power_supplies=power_supplies,
        )

    async def get_full_device_state(self) -> DeviceState:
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
        ) = await asyncio.gather(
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
        )
        device = Device(
            id=self._host,
            hostname=device_info.hostname,
            vendor="huawei",
            platform="VRP",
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
        """Apply configuration via system-view. Huawei uses save, not commit."""
        all_commands = [self.config_mode_command, *commands, self.exit_config_command]
        if commit:
            all_commands.append("save")
        results = await self.run_commands(all_commands)
        output = "\n".join(r.output for r in results)
        success = all(r.success for r in results)
        return ConfigResult(
            success=success,
            commands_sent=commands,
            output=output,
            error=None if success else "One or more commands failed",
        )

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _classify_interface_type(name: str) -> str:
        name_lower = name.lower()
        if "loopback" in name_lower or name_lower.startswith("lo"):
            return "loopback"
        if "vlanif" in name_lower or name_lower.startswith("vlan"):
            return "vlanif"
        if "eth-trunk" in name_lower or "trunk" in name_lower:
            return "lag"
        if "tunnel" in name_lower:
            return "tunnel"
        if "null" in name_lower or "inloop" in name_lower:
            return "virtual"
        if "meth" in name_lower:
            return "mgmt"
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
    def _normalize_arp_entry_type(raw: str) -> str:
        """Map Huawei ARP type (e.g. D-0) to model literal."""
        s = (raw or "").lower()
        if "s" in s or "static" in s:
            return "static"
        if "l" in s or "local" in s:
            return "local"
        return "dynamic"

    @staticmethod
    def _normalize_mac_entry_type(raw: str) -> str:
        """Map Huawei MAC type to model literal."""
        s = (raw or "").lower()
        if "s" in s or "static" in s:
            return "static"
        if "b" in s or "blackhole" in s:
            return "blackhole"
        return "dynamic"

    @staticmethod
    def _parse_percent(raw: str | None) -> float | None:
        """Parse '24.14%' or '0%' or '--' into float or None."""
        if not raw:
            return None
        raw = raw.strip().rstrip("%")
        if raw in ("--", "-", ""):
            return None
        try:
            return float(raw)
        except ValueError:
            return None

    @staticmethod
    def _normalize_protocol(raw: str) -> str:
        s = raw.lower().strip()
        if s.startswith("o") and s not in ("ospf",):
            return "ospf"
        mapping = {
            "direct": "connected",
            "static": "static",
            "ospf": "ospf",
            "bgp": "bgp",
            "isis": "isis",
            "rip": "rip",
            "unr": "static",
            "b": "bgp",
        }
        return mapping.get(s, "static")
