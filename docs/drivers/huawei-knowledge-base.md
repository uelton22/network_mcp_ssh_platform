# Huawei VRP Driver Knowledge Base

> Source: Huawei S1720, S2700, S5700, S6720 — V200R011C10 Command Reference
> Last Updated: 2026-03-05

---

## 1. Platform Information

| Property | Value |
|----------|-------|
| Platform | Huawei VRP (Versatile Routing Platform) |
| Supported Models | S1720, S2700, S5700, S6720 series |
| Firmware | V200R011C10 |
| CLI Prefix | `display` (show equivalent) |
| Config Mode | `system-view` |
| Undo Prefix | `undo` (negation) |
| Config Save | `save` (user view) |
| Pager Disable | `screen-length 0 temporary` |

---

## 2. CLI Prompt Patterns

| Mode | Prompt Pattern | Regex |
|------|---------------|-------|
| User View | `<hostname>` | `<[\w\-\.]+>` |
| System View | `[hostname]` | `\[[\w\-\.]+\]` |
| Interface View | `[hostname-GE0/0/1]` | `\[[\w\-\.]+-[\w/]+\]` |
| VLAN View | `[hostname-vlan10]` | `\[[\w\-\.]+-vlan\d+\]` |
| OSPF View | `[hostname-ospf-1]` | `\[[\w\-\.]+-ospf-\d+\]` |
| BGP View | `[hostname-bgp]` | `\[[\w\-\.]+-bgp\]` |
| VPN Instance View | `[hostname-vpn-VRF1]` | `\[[\w\-\.]+-vpn-[\w]+\]` |

**Combined Pattern:** `[<\[][\w\-\.]+(?:-[\w/\-\.]+)*[>\]]\s*$`

---

## 3. Session Initialization

Commands to execute immediately after SSH connection:

```
screen-length 0 temporary
```

This disables pagination for the current session. Without this, output will pause at `---- More ----` prompts.

---

## 4. Command Categories for Automation

### 4.1 System / Device Information

| Operation | Command | TTP Template | Priority |
|-----------|---------|-------------|----------|
| Device version & uptime | `display version` | `display_version.ttp` | P0 |
| Running configuration | `display current-configuration` | N/A (raw text) | P0 |
| Running config section | `display current-configuration interface {if}` | N/A | P1 |
| Device hardware | `display device` | `display_device.ttp` | P1 |
| Serial number (ESN) | `display esn` | `display_esn.ttp` | P0 |
| CPU usage | `display cpu-usage` | `display_cpu_usage.ttp` | P1 |
| Memory usage | `display memory-usage` | `display_memory_usage.ttp` | P1 |
| Fan status | `display fan` | `display_fan.ttp` | P2 |
| Power status | `display power` | `display_power.ttp` | P2 |
| Temperature | `display temperature` | `display_temperature.ttp` | P2 |
| Transceiver info | `display transceiver` | `display_transceiver.ttp` | P1 |
| Transceiver diag | `display transceiver diagnosis interface {if}` | `display_transceiver_diag.ttp` | P2 |
| Active alarms | `display alarm active` | `display_alarm_active.ttp` | P1 |
| Users logged in | `display users` | `display_users.ttp` | P2 |

### 4.2 Interfaces

| Operation | Command | TTP Template | Priority |
|-----------|---------|-------------|----------|
| All interfaces brief | `display interface brief` | `display_interface_brief.ttp` | P0 |
| Interface detail | `display interface {type} {num}` | `display_interface_detail.ttp` | P0 |
| IP interfaces brief | `display ip interface brief` | `display_ip_interface_brief.ttp` | P0 |
| Interface descriptions | `display interface description` | `display_interface_description.ttp` | P1 |
| Interface counters | `display counters interface {if}` | `display_counters_interface.ttp` | P0 |
| Error counters | `display counters error` | `display_counters_error.ttp` | P1 |
| Counter rates | `display counters rate` | `display_counters_rate.ttp` | P1 |

### 4.3 VLANs

| Operation | Command | TTP Template | Priority |
|-----------|---------|-------------|----------|
| All VLANs | `display vlan` | `display_vlan.ttp` | P0 |
| VLAN detail | `display vlan {id} verbose` | `display_vlan_verbose.ttp` | P1 |
| Port VLAN assignments | `display port vlan` | `display_port_vlan.ttp` | P1 |

### 4.4 Eth-Trunk / LAG

| Operation | Command | TTP Template | Priority |
|-----------|---------|-------------|----------|
| All Eth-Trunks | `display eth-trunk` | `display_eth_trunk.ttp` | P0 |
| Specific Eth-Trunk | `display eth-trunk {num}` | `display_eth_trunk_detail.ttp` | P0 |
| LACP brief | `display lacp brief` | `display_lacp_brief.ttp` | P0 |
| Trunk membership | `display trunkmembership eth-trunk {num}` | `display_trunkmembership.ttp` | P1 |

### 4.5 OSPF

| Operation | Command | TTP Template | Priority |
|-----------|---------|-------------|----------|
| Neighbors brief | `display ospf peer brief` | `display_ospf_peer_brief.ttp` | P0 |
| Neighbors detail | `display ospf peer` | `display_ospf_peer.ttp` | P1 |
| OSPF routing | `display ospf routing` | `display_ospf_routing.ttp` | P1 |
| OSPF interfaces | `display ospf interface` | `display_ospf_interface.ttp` | P1 |
| OSPF LSDB | `display ospf lsdb` | `display_ospf_lsdb.ttp` | P2 |
| OSPF brief | `display ospf brief` | `display_ospf_brief.ttp` | P1 |

### 4.6 BGP

| Operation | Command | TTP Template | Priority |
|-----------|---------|-------------|----------|
| BGP peers | `display bgp peer` | `display_bgp_peer.ttp` | P0 |
| BGP peers verbose | `display bgp peer verbose` | `display_bgp_peer_verbose.ttp` | P1 |
| BGP routes | `display bgp routing-table` | `display_bgp_routing_table.ttp` | P1 |
| BGP route detail | `display bgp routing-table {prefix}` | `display_bgp_route_detail.ttp` | P2 |
| BGP VPNv4 routes | `display bgp vpnv4 routing-table` | `display_bgp_vpnv4.ttp` | P1 |
| Advertised routes | `display bgp routing-table peer {ip} advertised-routes` | `display_bgp_advertised.ttp` | P2 |
| Received routes | `display bgp routing-table peer {ip} received-routes` | `display_bgp_received.ttp` | P2 |

### 4.7 IP Routing

| Operation | Command | TTP Template | Priority |
|-----------|---------|-------------|----------|
| Routing table | `display ip routing-table` | `display_ip_routing_table.ttp` | P0 |
| Route by prefix | `display ip routing-table {prefix} {mask}` | N/A (reuse) | P1 |
| Routes by protocol | `display ip routing-table protocol {proto}` | N/A (reuse) | P1 |
| Routing stats | `display ip routing-table statistics` | `display_routing_stats.ttp` | P1 |
| VPN routing table | `display ip routing-table vpn-instance {vrf}` | N/A (reuse) | P1 |
| FIB | `display fib` | `display_fib.ttp` | P2 |

### 4.8 MPLS

| Operation | Command | TTP Template | Priority |
|-----------|---------|-------------|----------|
| MPLS LSP | `display mpls lsp` | `display_mpls_lsp.ttp` | P1 |
| MPLS LSP verbose | `display mpls lsp verbose` | `display_mpls_lsp_verbose.ttp` | P2 |
| MPLS interfaces | `display mpls interface` | `display_mpls_interface.ttp` | P1 |
| Static LSP | `display mpls static-lsp` | `display_mpls_static_lsp.ttp` | P2 |

### 4.9 LDP

| Operation | Command | TTP Template | Priority |
|-----------|---------|-------------|----------|
| LDP sessions | `display mpls ldp session` | `display_mpls_ldp_session.ttp` | P0 |
| LDP sessions verbose | `display mpls ldp session verbose` | `display_mpls_ldp_session_verbose.ttp` | P1 |
| LDP peers | `display mpls ldp peer` | `display_mpls_ldp_peer.ttp` | P1 |
| LDP interfaces | `display mpls ldp interface` | `display_mpls_ldp_interface.ttp` | P1 |
| LDP LSPs | `display mpls ldp lsp` | `display_mpls_ldp_lsp.ttp` | P2 |

### 4.10 VPN / VRF

| Operation | Command | TTP Template | Priority |
|-----------|---------|-------------|----------|
| VPN instances | `display ip vpn-instance` | `display_ip_vpn_instance.ttp` | P0 |
| VPN instance detail | `display ip vpn-instance verbose` | `display_ip_vpn_instance_verbose.ttp` | P1 |
| VPN interfaces | `display ip vpn-instance {name} interface` | `display_vpn_interface.ttp` | P1 |

### 4.11 VPLS

| Operation | Command | TTP Template | Priority |
|-----------|---------|-------------|----------|
| All VSIs | `display vsi` | `display_vsi.ttp` | P1 |
| VSI detail | `display vsi verbose` | `display_vsi_verbose.ttp` | P1 |
| VPLS connections | `display vpls connection` | `display_vpls_connection.ttp` | P1 |

### 4.12 VPWS / VLL

| Operation | Command | TTP Template | Priority |
|-----------|---------|-------------|----------|
| L2 VCs | `display mpls l2vc` | `display_mpls_l2vc.ttp` | P1 |
| L2 VCs brief | `display mpls l2vc brief` | `display_mpls_l2vc_brief.ttp` | P1 |
| L2VPN overview | `display mpls l2vpn` | `display_mpls_l2vpn.ttp` | P1 |

### 4.13 LLDP

| Operation | Command | TTP Template | Priority |
|-----------|---------|-------------|----------|
| LLDP neighbors | `display lldp neighbor` | `display_lldp_neighbor.ttp` | P0 |
| LLDP neighbors brief | `display lldp neighbor brief` | `display_lldp_neighbor_brief.ttp` | P0 |
| LLDP local info | `display lldp local` | `display_lldp_local.ttp` | P2 |
| LLDP statistics | `display lldp statistics` | `display_lldp_statistics.ttp` | P2 |

### 4.14 ARP

| Operation | Command | TTP Template | Priority |
|-----------|---------|-------------|----------|
| ARP table | `display arp` | `display_arp.ttp` | P0 |
| ARP by interface | `display arp interface {if}` | N/A (reuse) | P1 |
| ARP by VPN | `display arp vpn-instance {vrf}` | N/A (reuse) | P1 |

### 4.15 MAC Address Table

| Operation | Command | TTP Template | Priority |
|-----------|---------|-------------|----------|
| MAC table | `display mac-address` | `display_mac_address.ttp` | P0 |
| MAC by VLAN | `display mac-address vlan {id}` | N/A (reuse) | P1 |
| MAC summary | `display mac-address summary` | `display_mac_summary.ttp` | P1 |

### 4.16 STP

| Operation | Command | TTP Template | Priority |
|-----------|---------|-------------|----------|
| STP brief | `display stp brief` | `display_stp_brief.ttp` | P1 |
| STP region | `display stp region-configuration` | `display_stp_region.ttp` | P2 |

### 4.17 BFD

| Operation | Command | TTP Template | Priority |
|-----------|---------|-------------|----------|
| BFD sessions | `display bfd session all` | `display_bfd_session.ttp` | P1 |

### 4.18 VRRP

| Operation | Command | TTP Template | Priority |
|-----------|---------|-------------|----------|
| VRRP brief | `display vrrp brief` | `display_vrrp_brief.ttp` | P1 |

### 4.19 Diagnostics

| Operation | Command | TTP Template | Priority |
|-----------|---------|-------------|----------|
| Ping | `ping -c {count} {dest}` | `ping_result.ttp` | P1 |
| Ping from source | `ping -a {src} {dest}` | N/A (reuse) | P1 |
| Traceroute | `tracert {dest}` | `tracert_result.ttp` | P1 |
| LSP ping | `ping lsp {prefix} {mask}` | `ping_lsp_result.ttp` | P2 |

---

## 5. Configuration Mode Commands

### Enter/Exit Config

| Action | Command | View |
|--------|---------|------|
| Enter system view | `system-view` | User View |
| Exit to user view | `return` | Any config view |
| Exit one level up | `quit` | Any config view |
| Save config | `save` | User View |

### Interface Configuration

```
system-view
interface {type} {num}
 description {text}
 ip address {ip} {mask}
 mtu {value}
 undo shutdown
return
save
```

### VLAN Configuration

```
system-view
vlan {id}
 name {text}
 description {text}
quit
interface {type} {num}
 port link-type {access|trunk|hybrid}
 port trunk allow-pass vlan {id-list}
return
save
```

---

## 6. Special CLI Behaviors

| Behavior | Description | Handling |
|----------|-------------|---------|
| Pagination | `---- More ----` in long output | `screen-length 0 temporary` on login |
| Confirm prompts | `Continue? [Y/N]:` | Send `Y` for safe operations |
| Error prefix | `Error:` or `Info:` in output | Detect and classify |
| Command not found | `% Unrecognized command` | Return as CLI error |
| Incomplete command | `% Incomplete command` | Return as CLI error |
| Ambiguous command | `% Ambiguous command` | Return as CLI error |

---

## 7. Interface Naming Convention

| Type | Pattern | Example |
|------|---------|---------|
| GigabitEthernet | `GigabitEthernet{slot}/{subslot}/{port}` | `GigabitEthernet0/0/1` |
| 10GE | `10GE{slot}/{subslot}/{port}` | `10GE0/0/1` |
| 40GE | `40GE{slot}/{subslot}/{port}` | `40GE0/0/1` |
| 100GE | `100GE{slot}/{subslot}/{port}` | `100GE0/0/1` |
| Eth-Trunk | `Eth-Trunk{id}` | `Eth-Trunk1` |
| Vlanif | `Vlanif{id}` | `Vlanif100` |
| LoopBack | `LoopBack{id}` | `LoopBack0` |
| Tunnel | `Tunnel{id}` | `Tunnel0` |
| NULL | `NULL0` | `NULL0` |
