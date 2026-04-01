# Datacom DmOS Driver Knowledge Base

> Source: Datacom DmOS 12.0.0 Command Reference
> Last Updated: 2026-03-05

---

## 1. Platform Information

| Property | Value |
|----------|-------|
| Platform | Datacom DmOS (Data Management Operating System) |
| Supported Models | DM4610, DM4270, DM4100 series |
| Firmware | DmOS 12.0.0 |
| CLI Prefix | `show` (display equivalent) |
| Config Mode | `config terminal` (or `config`) |
| Negation Prefix | `no` |
| Config Apply | `commit` (commit-based like Junos/ConfD) |
| Rollback | `commit confirmed <minutes>` |
| Pager Disable | `paginate false` |
| JSON Output | **NOT SUPPORTED** (`| display json` not available) |
| CSV Output | `| csv` (limited, some commands only) |

---

## 2. CLI Prompt Patterns

| Mode | Prompt Pattern | Regex |
|------|---------------|-------|
| Operational | `hostname#` | `[\w\-\.]+#\s*$` |
| Config | `hostname(config)#` | `[\w\-\.]+\(config\)#\s*$` |
| Config-BGP | `hostname(config-bgp-65000)#` | `[\w\-\.]+\(config-[\w\-]+\)#\s*$` |
| Config-Interface | `hostname(config-interface-...)#` | same as above |

**Combined Pattern:** `[\w\-\.]+(?:\([\w\-]+\))?#\s*$`

---

## 3. Session Initialization

Commands to execute immediately after SSH connection:

```
paginate false
```

This disables pagination for the current session. Alternative persistent option (in config mode):

```
session paginate false
```

---

## 4. Critical Difference: Commit-Based Configuration

Datacom DmOS uses a **commit-based** configuration model (similar to Junos/ConfD):

1. Enter config mode: `config terminal`
2. Make changes (in candidate config)
3. Validate: `commit check`
4. Apply: `commit`
5. Rollback option: `commit confirmed <minutes>` (auto-rollback if not confirmed)

This is fundamentally different from Huawei which uses `save`. The driver must handle:
- Always `commit` after configuration changes
- Support `commit check` for dry-run validation
- Support `commit confirmed` for safe rollback

---

## 5. Command Categories for Automation

### 5.1 System / Device Information

| Operation | Command | TTP Template | Priority |
|-----------|---------|-------------|----------|
| Hardware inventory | `show inventory` | `show_inventory.ttp` | P0 |
| Running configuration | `show running-config` | N/A (raw text) | P0 |
| Config section | `show running-config {section}` | N/A | P1 |
| CPU usage | `show system cpu` | `show_system_cpu.ttp` | P1 |
| CPU detail | `show system cpu detail` | `show_system_cpu_detail.ttp` | P2 |
| Memory usage | `show system memory` | `show_system_memory.ttp` | P1 |
| Memory detail | `show system memory detail` | `show_system_memory_detail.ttp` | P2 |
| Environment (temp/fans/psu) | `show environment` | `show_environment.ttp` | P1 |
| Active alarms | `show alarm` | `show_alarm.ttp` | P1 |
| Active sessions | `who` | `who.ttp` | P2 |

### 5.2 Interfaces

| Operation | Command | TTP Template | Priority |
|-----------|---------|-------------|----------|
| All interfaces link status | `show interface link` | `show_interface_link.ttp` | P0 |
| Interface by type | `show interface link {type}` | N/A (reuse) | P1 |
| Interface detail | `show interface {type} {c/s/p}` | `show_interface_detail.ttp` | P0 |
| Interface statistics | `show interface {type} {c/s/p} statistics` | `show_interface_statistics.ttp` | P0 |
| Interface utilization | `show interface utilization` | `show_interface_utilization.ttp` | P0 |
| Interface utilization L1 | `show interface utilization l1` | N/A (reuse) | P1 |
| Interface utilization L2 | `show interface utilization l2` | N/A (reuse) | P1 |

**`show interface link` output fields:**
- CHASSIS ID, SLOT ID, PORT ID, Link, Shutdown, Speed, Duplex, Disabled by, Blocked by, Parent LAG

**`show interface {type} {c/s/p}` output fields:**
- Port admin, Negotiation, Speed, Duplex, Flow-Control, MDIX, FEC, MTU, Description
- Link Status, Speed/Duplex, Flow Control, SNMP ifIndex, Last up/down time

### 5.3 LAG / Link Aggregation

| Operation | Command | TTP Template | Priority |
|-----------|---------|-------------|----------|
| LAG summary | `show link-aggregation brief` | `show_link_aggregation_brief.ttp` | P0 |
| LAG member interfaces | `show link-aggregation interfaces` | `show_link_aggregation_interfaces.ttp` | P0 |
| LACP brief | `show link-aggregation lacp brief` | `show_link_aggregation_lacp_brief.ttp` | P1 |
| LACP detail | `show link-aggregation lacp detail` | `show_link_aggregation_lacp_detail.ttp` | P2 |
| MC-LAG status | `show link-aggregation mc-lag` | `show_link_aggregation_mclag.ttp` | P2 |

**`show link-aggregation brief` output fields:**
- LAG ID, State (up/down/MC-LAG standby), Mode (static/lacp), SNMP ifIndex, Description

**`show link-aggregation interfaces` output fields:**
- LAG ID, Interface Name, Oper Status, Aggregation Status (active/inactive), LACP Status

### 5.4 OSPF

| Operation | Command | TTP Template | Priority |
|-----------|---------|-------------|----------|
| OSPF neighbors brief | `show ip ospf neighbor brief` | `show_ip_ospf_neighbor_brief.ttp` | P0 |
| OSPF neighbors detail | `show ip ospf neighbor detail` | `show_ip_ospf_neighbor_detail.ttp` | P1 |
| OSPF database brief | `show ip ospf database brief` | `show_ip_ospf_database_brief.ttp` | P2 |
| OSPF database detail | `show ip ospf database detail` | `show_ip_ospf_database_detail.ttp` | P2 |
| OSPF interfaces brief | `show ip ospf interface brief` | `show_ip_ospf_interface_brief.ttp` | P1 |
| OSPF interfaces detail | `show ip ospf interface detail` | `show_ip_ospf_interface_detail.ttp` | P2 |
| Clear OSPF process | `clear ospf process {id}` | N/A | P2 |

**`show ip ospf neighbor brief` output fields:**
- Neighbor-ID, Priority, State, Interface-address, Interface-name

### 5.5 BGP

| Operation | Command | TTP Template | Priority |
|-----------|---------|-------------|----------|
| BGP summary | `show ip bgp summary` | `show_ip_bgp_summary.ttp` | P0 |
| BGP neighbors brief | `show ip bgp neighbor brief` | `show_ip_bgp_neighbor_brief.ttp` | P0 |
| BGP neighbors detail | `show ip bgp neighbor detail` | `show_ip_bgp_neighbor_detail.ttp` | P1 |
| BGP routes | `show ip bgp route` | `show_ip_bgp_route.ttp` | P1 |
| BGP VRF summary | `show ip bgp vrf {vrf} summary` | N/A (reuse) | P1 |
| BGP VRF neighbors | `show ip bgp vrf {vrf} neighbor` | N/A (reuse) | P1 |
| Clear BGP neighbor | `clear bgp neighbor ip {ip}` | N/A | P2 |
| Clear BGP soft | `clear bgp soft` | N/A | P2 |

### 5.6 IP Routing

| Operation | Command | TTP Template | Priority |
|-----------|---------|-------------|----------|
| Routing table | `show ip route` | `show_ip_route.ttp` | P0 |
| Routes by protocol | `show ip route {protocol}` | N/A (reuse) | P1 |
| Route summary | `show ip route summary` | `show_ip_route_summary.ttp` | P1 |
| Specific route | `show ip route destination {prefix}` | N/A (reuse) | P1 |
| VRF routes | `show ip route vrf {vrf}` | N/A (reuse) | P1 |
| RIB | `show ip rib` | `show_ip_rib.ttp` | P2 |
| FIB brief | `show ip fib brief` | `show_ip_fib_brief.ttp` | P2 |

**`show ip route` output format:**
- Type, Destination, Next-hop, Age, AD, Metric, Interface

### 5.7 MPLS / LDP

| Operation | Command | TTP Template | Priority |
|-----------|---------|-------------|----------|
| LDP neighbors brief | `show mpls ldp neighbor brief` | `show_mpls_ldp_neighbor_brief.ttp` | P0 |
| LDP neighbors detail | `show mpls ldp neighbor detail` | `show_mpls_ldp_neighbor_detail.ttp` | P1 |
| LDP database | `show mpls ldp database` | `show_mpls_ldp_database.ttp` | P1 |
| LDP database for prefix | `show mpls ldp database {prefix}` | N/A (reuse) | P2 |
| LDP parameters | `show mpls ldp parameters brief` | `show_mpls_ldp_parameters.ttp` | P1 |

**`show mpls ldp neighbor brief` output fields:**
- Neighbor, LDP-ID, State, Nbr type

**`show mpls ldp database` output fields:**
- Network Prefix, UpStream LSR-ID, Label, DownStream LSR-ID, Label, State (A/NS)

### 5.8 VPLS

| Operation | Command | TTP Template | Priority |
|-----------|---------|-------------|----------|
| VPLS brief | `show mpls l2vpn vpls brief` | `show_mpls_l2vpn_vpls_brief.ttp` | P1 |
| VPLS detail | `show mpls l2vpn vpls detail` | `show_mpls_l2vpn_vpls_detail.ttp` | P1 |

### 5.9 VPWS

| Operation | Command | TTP Template | Priority |
|-----------|---------|-------------|----------|
| VPWS brief | `show mpls l2vpn vpws brief` | `show_mpls_l2vpn_vpws_brief.ttp` | P1 |
| VPWS detail | `show mpls l2vpn vpws detail` | `show_mpls_l2vpn_vpws_detail.ttp` | P1 |

### 5.10 LLDP

| Operation | Command | TTP Template | Priority |
|-----------|---------|-------------|----------|
| LLDP neighbors | `show lldp neighbor` | `show_lldp_neighbor.ttp` | P0 |
| LLDP neighbors brief | `show lldp neighbor brief` | `show_lldp_neighbor_brief.ttp` | P0 |
| LLDP neighbors detail | `show lldp neighbor detail` | `show_lldp_neighbor_detail.ttp` | P1 |
| LLDP statistics | `show lldp statistics` | `show_lldp_statistics.ttp` | P2 |

### 5.11 VPN / VRF

| Operation | Command | TTP Template | Priority |
|-----------|---------|-------------|----------|
| VRF list | `show vrf` | `show_vrf.ttp` | P0 |

### 5.12 ARP (Host Table)

| Operation | Command | TTP Template | Priority |
|-----------|---------|-------------|----------|
| ARP table | `show ip host-table brief` | `show_ip_host_table_brief.ttp` | P0 |
| ARP all VRFs | `show ip host-table vrf all brief` | N/A (reuse) | P1 |
| ARP specific VRF | `show ip host-table vrf {vrf} brief` | N/A (reuse) | P1 |
| Clear ARP | `clear ip host-table` | N/A | P2 |

**`show ip host-table brief` output fields:**
- VRF-name, Address, MAC, Logical interface, Physical interface, Type

### 5.13 MAC Address Table

| Operation | Command | TTP Template | Priority |
|-----------|---------|-------------|----------|
| MAC table | `show mac-address-table brief` | `show_mac_address_table_brief.ttp` | P0 |
| MAC by VLAN | `show mac-address-table vlan {id}` | N/A (reuse) | P1 |
| MAC by interface | `show mac-address-table interface {if}` | N/A (reuse) | P1 |
| MAC count | `show mac-address-table count` | `show_mac_count.ttp` | P1 |
| Clear MAC | `clear mac address-table` | N/A | P2 |

### 5.14 STP

| Operation | Command | TTP Template | Priority |
|-----------|---------|-------------|----------|
| STP brief | `show spanning-tree brief` | `show_spanning_tree_brief.ttp` | P1 |
| STP detail | `show spanning-tree detail` | `show_spanning_tree_detail.ttp` | P2 |

### 5.15 BFD

| Operation | Command | TTP Template | Priority |
|-----------|---------|-------------|----------|
| BFD sessions | `show bfd session brief` | `show_bfd_session_brief.ttp` | P1 |

### 5.16 Diagnostics

| Operation | Command | TTP Template | Priority |
|-----------|---------|-------------|----------|
| Ping | `ping {dest} count {count}` | `ping_result.ttp` | P1 |
| Ping from source | `ping {dest} source {src}` | N/A (reuse) | P1 |
| Ping VRF | `ping {dest} vrf {vrf}` | N/A (reuse) | P1 |
| Traceroute | `traceroute {dest}` | `traceroute_result.ttp` | P1 |

---

## 6. Configuration Mode Commands

### Enter/Exit Config

| Action | Command | Mode |
|--------|---------|------|
| Enter config | `config terminal` or `config` | Operational |
| Exit config | `exit` | Config |
| Run show in config | `do show ...` | Config |
| Validate config | `commit check` | Config |
| Apply config | `commit` | Config |
| Apply with rollback | `commit confirmed <minutes>` | Config |
| Abort pending | `commit abort` | Config |

### Interface Configuration

```
config terminal
interface {type} {c/s/p}
 description {text}
 mtu {value}
 no shutdown
exit
commit
```

### L3 Interface Configuration

```
config terminal
interface l3 {name}
 vlan-id {vlan}
 ipv4 address {ip}/{mask}
exit
commit
```

### VLAN Configuration

```
config terminal
dot1q vlan {id}
 interface {name} tagged
 interface {name} untagged
exit
commit
```

---

## 7. Special CLI Behaviors

| Behavior | Description | Handling |
|----------|-------------|---------|
| Pagination | `--More--` in long output | `paginate false` on login |
| Commit required | Config changes not active until commit | Always `commit` after changes |
| Candidate config | Edits are in candidate, not running | `commit` to activate |
| `do` keyword | Run show commands in config mode | Use `do show ...` |
| Pipe filters | `| include`, `| exclude`, `| begin`, `| csv` | Useful for filtering |
| Config exclusive | `config exclusive` locks config for user | Use for safe changes |
| Confirm prompts | `Proceed? [no,yes]` | Send `yes` for safe operations |

---

## 8. Interface Naming Convention

| Type | Pattern | Example |
|------|---------|---------|
| GigabitEthernet | `gigabit-ethernet-{c}/{s}/{p}` | `gigabit-ethernet-1/1/1` |
| 10GigabitEthernet | `ten-gigabit-ethernet-{c}/{s}/{p}` | `ten-gigabit-ethernet-1/1/1` |
| 25GigabitEthernet | `twenty-five-g-ethernet-{c}/{s}/{p}` | `twenty-five-g-ethernet-1/1/1` |
| 40GigabitEthernet | `forty-gigabit-ethernet-{c}/{s}/{p}` | `forty-gigabit-ethernet-1/1/1` |
| 100GigabitEthernet | `hundred-gigabit-ethernet-{c}/{s}/{p}` | `hundred-gigabit-ethernet-1/1/1` |
| 200GigabitEthernet | `two-hundred-g-ethernet-{c}/{s}/{p}` | `two-hundred-g-ethernet-1/1/1` |
| 400GigabitEthernet | `four-hundred-g-ethernet-{c}/{s}/{p}` | `four-hundred-g-ethernet-1/1/1` |
| LAG | `lag-{id}` | `lag-1` |
| L3 Interface | `l3-{name}` | `l3-vlan100` |
| Loopback | `loopback-{id}` | `loopback-1` |
| Management | `mgmt-{c}/{s}/{p}` | `mgmt-1/1/1` |

---

## 9. Key Differences from Huawei

| Aspect | Huawei VRP | Datacom DmOS |
|--------|-----------|--------------|
| Show prefix | `display` | `show` |
| Config entry | `system-view` | `config terminal` |
| Config save | `save` (user view) | `commit` (config mode) |
| Negation | `undo` | `no` |
| Interface names | `GigabitEthernet0/0/1` | `gigabit-ethernet-1/1/1` |
| LAG names | `Eth-Trunk1` | `lag-1` |
| VLANIF | `Vlanif100` | `l3-vlan100` |
| Pager disable | `screen-length 0 temporary` | `paginate false` |
| JSON output | Not available | Not available (unreliable) |
| Config model | Immediate (save to persist) | Commit-based (candidate config) |
| ARP command | `display arp` | `show ip host-table brief` |
| Loopback | `LoopBack0` | `loopback-1` |
| Config in show | `display` works in system-view | `do show` in config mode |
