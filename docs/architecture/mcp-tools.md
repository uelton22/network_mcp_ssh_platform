# MCP Tools Architecture — Network Digital Twin Platform

> Version: 1.1.0
> Status: Draft
> Last Updated: 2026-03-06

---

## 1. Overview

MCP Tools are the **public interface** of the platform. Every capability — from collecting interface data to configuring OSPF — is exposed as an MCP tool. This enables consumption by:

- AI Chat agents (Claude, GPT, etc.)
- Python scripts via MCP client SDK
- Go applications via MCP protocol
- CLI tools
- Orchestration platforms (LangGraph, OpenClaw)
- Cron jobs for periodic collection

---

## 2. Tool Categories

### Category 0: Vendor Discovery Tools

| Tool Name | Description | Parameters | Returns |
|-----------|-------------|------------|---------|
| `detect_device_vendor` | Detect vendor of a network device | `device`, `force?` | VendorDetection |
| `bulk_detect_vendors` | Detect vendor for multiple devices | `devices`, `force?` | list[VendorDetection] |

> **Note:** `force=True` bypasses cache and re-runs the full detection pipeline.

### Category 1: Device Information Tools

| Tool Name | Description | Parameters | Returns |
|-----------|-------------|------------|---------|
| `get_device_info` | Retrieve device identification and health | `device` | DeviceInfo |
| `get_device_config` | Get running configuration | `device`, `section?` | string (config text) |
| `get_device_status` | CPU, memory, temperature, fans | `device` | DeviceStatus |
| `get_device_inventory` | Hardware inventory, serial numbers | `device` | Inventory |
| `get_full_device_state` | Complete device state snapshot | `device` | DeviceState |

### Category 2: Interface Tools

| Tool Name | Description | Parameters | Returns |
|-----------|-------------|------------|---------|
| `get_interfaces` | List all interfaces (brief) | `device` | list[Interface] |
| `get_interface_detail` | Detailed info for one interface | `device`, `interface` | InterfaceDetail |
| `get_interface_counters` | Traffic counters for interface | `device`, `interface` | InterfaceCounters |
| `get_interface_utilization` | Bandwidth utilization | `device`, `interface?` | list[InterfaceUtilization] |
| `get_interface_errors` | Error counters | `device` | list[InterfaceErrors] |
| `get_ip_interfaces` | Interfaces with IP addresses | `device` | list[IPInterface] |

### Category 3: LAG / Link Aggregation Tools

| Tool Name | Description | Parameters | Returns |
|-----------|-------------|------------|---------|
| `get_lag_summary` | List all LAG/Eth-Trunk groups | `device` | list[LAG] |
| `get_lag_members` | Members of specific LAG | `device`, `lag_id` | list[LAGMember] |
| `get_lag_detail` | Full LAG details with members | `device`, `lag_id` | LAGDetail |
| `get_lacp_status` | LACP negotiation status | `device` | list[LACPStatus] |

### Category 4: Routing Protocol Tools

| Tool Name | Description | Parameters | Returns |
|-----------|-------------|------------|---------|
| `get_ospf_neighbors` | OSPF neighbor adjacencies | `device`, `process_id?` | list[OSPFNeighbor] |
| `get_ospf_routes` | OSPF routing table | `device` | list[OSPFRoute] |
| `get_ospf_interfaces` | OSPF-enabled interfaces | `device` | list[OSPFInterface] |
| `get_ospf_database` | OSPF LSDB | `device` | list[OSPFLSA] |
| `get_bgp_peers` | BGP peer summary | `device` | list[BGPPeer] |
| `get_bgp_peer_detail` | Detailed BGP peer info | `device`, `peer_ip` | BGPPeerDetail |
| `get_bgp_routes` | BGP routing table | `device`, `prefix?` | list[BGPRoute] |
| `get_bgp_advertised_routes` | Routes advertised to peer | `device`, `peer_ip` | list[BGPRoute] |
| `get_bgp_received_routes` | Routes received from peer | `device`, `peer_ip` | list[BGPRoute] |
| `get_routing_table` | IP routing table (FIB) | `device`, `vrf?`, `protocol?` | list[Route] |
| `get_routing_summary` | Route count by protocol | `device` | RoutingSummary |

### Category 5: MPLS / LDP Tools

| Tool Name | Description | Parameters | Returns |
|-----------|-------------|------------|---------|
| `get_mpls_interfaces` | MPLS-enabled interfaces | `device` | list[MPLSInterface] |
| `get_mpls_lsp` | MPLS Label Switched Paths | `device` | list[MPLSLSP] |
| `get_mpls_lsp_detail` | Detailed LSP info | `device`, `prefix?` | list[MPLSLSPDetail] |
| `get_ldp_sessions` | LDP sessions/neighbors | `device` | list[LDPSession] |
| `get_ldp_session_detail` | Detailed LDP session | `device`, `peer?` | LDPSessionDetail |
| `get_ldp_database` | LDP label database | `device`, `prefix?` | list[LDPBinding] |
| `get_ldp_interfaces` | LDP-enabled interfaces | `device` | list[LDPInterface] |

### Category 6: L2VPN Service Tools (VPLS / VPWS)

| Tool Name | Description | Parameters | Returns |
|-----------|-------------|------------|---------|
| `get_vpls_services` | List all VPLS instances | `device` | list[VPLSService] |
| `get_vpls_detail` | Detailed VPLS info | `device`, `service_name` | VPLSServiceDetail |
| `get_vpls_connections` | VPLS PW connections | `device` | list[VPLSConnection] |
| `get_vpws_services` | List all VPWS/VLL circuits | `device` | list[VPWSService] |
| `get_vpws_detail` | Detailed VPWS info | `device`, `service_name` | VPWSServiceDetail |

### Category 7: L3VPN Tools

| Tool Name | Description | Parameters | Returns |
|-----------|-------------|------------|---------|
| `get_vpn_instances` | List all VRFs/VPN instances | `device` | list[VPNInstance] |
| `get_vpn_instance_detail` | VRF details (RD, RT) | `device`, `vrf_name` | VPNInstanceDetail |
| `get_vpn_routes` | Routing table for VRF | `device`, `vrf_name` | list[Route] |
| `get_vpnv4_routes` | VPNv4 BGP routes | `device` | list[VPNv4Route] |

### Category 8: LLDP / Neighbor Discovery Tools

| Tool Name | Description | Parameters | Returns |
|-----------|-------------|------------|---------|
| `get_lldp_neighbors` | LLDP neighbor table | `device` | list[LLDPNeighbor] |
| `get_lldp_neighbor_detail` | Detailed LLDP for interface | `device`, `interface` | LLDPNeighborDetail |
| `get_lldp_statistics` | LLDP protocol statistics | `device` | LLDPStatistics |

### Category 9: L2 Switching Tools

| Tool Name | Description | Parameters | Returns |
|-----------|-------------|------------|---------|
| `get_mac_table` | MAC address table | `device`, `vlan?`, `interface?` | list[MACEntry] |
| `get_mac_count` | MAC table count | `device` | MACCount |
| `get_arp_table` | ARP/host table | `device`, `vrf?`, `interface?` | list[ARPEntry] |
| `get_vlan_table` | VLAN configuration | `device` | list[VLAN] |
| `get_stp_status` | STP/RSTP/MSTP status | `device` | STPStatus |

### Category 10: BFD / VRRP Tools

| Tool Name | Description | Parameters | Returns |
|-----------|-------------|------------|---------|
| `get_bfd_sessions` | BFD session status | `device` | list[BFDSession] |
| `get_vrrp_status` | VRRP group status | `device` | list[VRRPGroup] |

### Category 11: Diagnostic Tools

| Tool Name | Description | Parameters | Returns |
|-----------|-------------|------------|---------|
| `ping` | ICMP ping | `device`, `destination`, `count?`, `source?`, `vrf?` | PingResult |
| `traceroute` | Traceroute | `device`, `destination`, `source?`, `vrf?` | TracerouteResult |
| `ping_mpls_lsp` | MPLS LSP ping | `device`, `prefix`, `mask` | PingResult |
| `traceroute_mpls_lsp` | MPLS LSP traceroute | `device`, `prefix`, `mask` | TracerouteResult |

### Category 12: Configuration Tools

| Tool Name | Description | Parameters | Returns |
|-----------|-------------|------------|---------|
| `configure_interface` | Configure interface parameters | `device`, `interface`, `description?`, `mtu?`, `shutdown?` | ConfigResult |
| `configure_vlan` | Create/modify VLAN | `device`, `vlan_id`, `name?`, `interfaces?` | ConfigResult |
| `configure_lag` | Create/modify LAG | `device`, `lag_id`, `mode?`, `members?` | ConfigResult |
| `configure_ospf` | Configure OSPF | `device`, `process_id`, `area_id`, `interfaces` | ConfigResult |
| `configure_bgp_neighbor` | Configure BGP peer | `device`, `as_number`, `peer_ip`, `remote_as` | ConfigResult |
| `apply_config` | Apply raw configuration lines | `device`, `commands` | ConfigResult |
| `backup_config` | Backup running config | `device` | string (config text) |
| `run_command` | Execute arbitrary CLI command | `device`, `command` | string (raw output) |
| `run_commands` | Execute multiple CLI commands | `device`, `commands` | list[CommandResult] |

### Category 13: High-Level Workflow Tools

| Tool Name | Description | Parameters | Returns |
|-----------|-------------|------------|---------|
| `lag_diagnostics` | Full LAG health analysis | `device`, `lag_id?` | LAGDiagnostics |
| `interface_health` | Interface health summary | `device` | InterfaceHealth |
| `ospf_diagnostics` | OSPF health analysis | `device` | OSPFDiagnostics |
| `bgp_diagnostics` | BGP session health | `device` | BGPDiagnostics |
| `mpls_diagnostics` | MPLS/LDP health check | `device` | MPLSDiagnostics |
| `link_utilization` | Link utilization report | `device` | LinkUtilization |
| `service_status` | VPLS/VPWS service health | `device`, `service_name?` | ServiceStatus |
| `network_discovery` | Discover topology from LLDP | `device` | DiscoveryResult |

### Category 14: Topology / Digital Twin Tools

| Tool Name | Description | Parameters | Returns |
|-----------|-------------|------------|---------|
| `get_network_topology` | Full network topology graph | (none) | NetworkTopology |
| `get_device_neighbors` | Direct neighbors of device | `device` | list[Neighbor] |
| `get_network_path` | Path between two devices | `source`, `destination` | list[PathHop] |
| `get_service_endpoints` | Service endpoint mapping | `service_type?` | list[ServiceEndpoint] |

---

## 3. Tool Design Principles

### 3.1 Parameter Conventions

| Parameter | Type | Description |
|-----------|------|-------------|
| `device` | `str` | Device identifier (hostname or management IP) |
| `vendor` | `str?` | **Optional.** Vendor name (e.g., "huawei", "datacom"). Auto-detected if not provided. |
| `interface` | `str` | Interface name (vendor-specific, e.g., "GigabitEthernet0/0/1") |
| `vrf` | `str` | VRF/VPN instance name (default: "default") |
| `vlan` | `int` | VLAN ID |
| `prefix` | `str` | IP prefix (e.g., "10.0.0.0/24") |
| `peer_ip` | `str` | Peer IP address |
| `lag_id` | `str` | LAG identifier (e.g., "Eth-Trunk1" or "lag-1") |
| `service_name` | `str` | Service name identifier |

### 3.2 Response Format

All tools return structured JSON. Errors return:

```json
{
    "error": true,
    "error_type": "connection_error",
    "message": "Failed to connect to device core-router-01: Connection refused",
    "device": "core-router-01"
}
```

### 3.3 Vendor Auto-Detection

The `vendor` parameter is **optional** on all tools. When not provided, the Vendor Resolver auto-detects the vendor using a 4-stage pipeline (cache → banner → prompt → command). This is transparent to the caller.

```python
# All three are valid:
get_interfaces(device="10.0.0.1")                    # auto-detect vendor
get_interfaces(device="10.0.0.1", vendor="huawei")   # explicit vendor
get_interfaces(device="core-router-01")               # hostname, auto-detect
```

### 3.4 Tool Registration

Tools are registered using the MCP Python SDK decorator:

```python
from mcp.server import Server

server = Server("network-digital-twin")

@server.tool()
async def get_interfaces(
    device: str,
    vendor: str | None = None,
) -> list[dict]:
    """
    Retrieve all interfaces from a network device.

    Returns a list of interfaces with status, speed, and description.
    Works with both Huawei and Datacom devices.
    Vendor is auto-detected if not provided.
    """
    driver = await get_driver_for_device(device, vendor)
    interfaces = await driver.get_interfaces()
    return [iface.model_dump() for iface in interfaces]
```

---

## 4. Tool Count Summary

| Category | Tools | Priority |
|----------|-------|----------|
| Vendor Discovery | 2 | P0 |
| Device Info | 5 | P0 |
| Interfaces | 6 | P0 |
| LAG | 4 | P0 |
| Routing | 11 | P0 |
| MPLS/LDP | 7 | P1 |
| VPLS/VPWS | 5 | P1 |
| L3VPN | 4 | P1 |
| LLDP | 3 | P0 |
| L2 Switching | 5 | P0 |
| BFD/VRRP | 2 | P2 |
| Diagnostics | 4 | P1 |
| Configuration | 9 | P1 |
| Workflows | 8 | P2 |
| Topology | 4 | P2 |
| **Total** | **79** | |

---

## 5. Implementation Priority

### Phase 1 (MVP) — P0 Tools
Core tools for basic device interrogation:
- `detect_device_vendor`, `bulk_detect_vendors`
- `get_device_info`, `get_device_config`, `get_full_device_state`
- `get_interfaces`, `get_interface_detail`, `get_interface_counters`
- `get_lag_summary`, `get_lag_members`
- `get_ospf_neighbors`, `get_bgp_peers`, `get_routing_table`
- `get_lldp_neighbors`
- `get_mac_table`, `get_arp_table`, `get_vlan_table`
- `run_command`, `run_commands`

### Phase 2 — P1 Tools
Advanced collection and configuration:
- MPLS/LDP tools
- VPLS/VPWS tools
- L3VPN tools
- Diagnostic tools (ping, traceroute)
- Configuration tools

### Phase 3 — P2 Tools
High-level analysis and topology:
- Workflow tools (diagnostics, health)
- Topology tools (discovery, path)
- BFD/VRRP tools
