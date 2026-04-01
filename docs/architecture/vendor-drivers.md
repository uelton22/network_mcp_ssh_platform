# Vendor Driver Architecture

> Version: 1.1.0
> Status: Draft
> Last Updated: 2026-03-06

---

## 1. Overview

The Vendor Driver Layer is the abstraction boundary between the platform and vendor-specific CLI behavior. It ensures that all upstream components (MCP Tools, Workflow Engine, Digital Twin) work with a **normalized, vendor-agnostic interface**, regardless of the underlying device vendor.

**Core Principle:** No vendor-specific logic exists outside the driver layer.

---

## 2. Architecture

```
              ┌──────────────────────────────────┐
              │       Vendor Resolver             │
              │  resolve_vendor(device, vendor?)  │
              │                                   │
              │  vendor provided → use it         │
              │  vendor=None → auto-detect:       │
              │    1. Cache (Redis)               │
              │    2. SSH Banner (socket)          │
              │    3. SSH Prompt (AsyncSSH)        │
              │    4. Command Fingerprint          │
              └──────────────┬───────────────────┘
                             │ vendor string
              ┌──────────────▼───────────────────┐
              │         Driver Factory            │
              │   get_driver(vendor) → Driver     │
              └──────────────┬───────────────────┘
                             │
              ┌──────────────▼───────────────────┐
              │         BaseDriver (ABC)          │
              │                                   │
              │  get_interfaces()                  │
              │  get_device_info()                 │
              │  get_ospf_neighbors()              │
              │  get_bgp_peers()                   │
              │  get_mpls_ldp_sessions()           │
              │  get_lldp_neighbors()              │
              │  get_routing_table()               │
              │  get_lag_members()                  │
              │  get_vpls_services()               │
              │  get_vpws_services()               │
              │  get_vpn_instances()               │
              │  get_mac_table()                   │
              │  get_arp_table()                   │
              │  run_command(cmd)                   │
              │  configure(commands)               │
              │  get_running_config()              │
              │  ...                               │
              └───────┬───────────────┬───────────┘
                      │               │
           ┌──────────▼──────┐  ┌─────▼──────────┐
           │  HuaweiDriver   │  │ DatacomDriver   │
           │                 │  │                 │
           │  commands.py    │  │  commands.py    │
           │  parsers.py     │  │  parsers.py     │
           │  templates/     │  │  templates/     │
           │  config_tpl/    │  │  config_tpl/    │
           └─────────────────┘  └─────────────────┘
```

---

## 3. Base Driver (Abstract)

The BaseDriver defines the contract that all vendor drivers must implement.

```python
from abc import ABC, abstractmethod
from typing import Any

class BaseDriver(ABC):
    vendor: str = ""
    platform: str = ""

    # Session lifecycle
    init_commands: list[str] = []
    prompt_pattern: str = ""
    config_mode_command: str = ""
    commit_command: str | None = None
    exit_config_command: str = "exit"

    # Capabilities
    capabilities: dict[str, bool] = {}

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
    async def get_mpls_lsp(self) -> list[MPLSLSP]: ...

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

    async def run_command(self, command: str) -> str:
        """Execute raw CLI command and return output."""
        ...

    async def configure(self, commands: list[str], commit: bool = True) -> ConfigResult:
        """Apply configuration commands."""
        ...
```

---

## 4. Command Registry

Each vendor driver has a command map that translates normalized operations into vendor-specific CLI commands.

### Huawei Command Map

```python
HUAWEI_COMMANDS = {
    # Device Info
    "device_info":          "display version",
    "running_config":       "display current-configuration",
    "running_config_section":"display current-configuration interface {section}",
    "device_status":        "display device",
    "serial_number":        "display esn",
    "cpu_usage":            "display cpu-usage",
    "memory_usage":         "display memory-usage",
    "transceiver":          "display transceiver",
    "transceiver_diag":     "display transceiver diagnosis interface {interface}",

    # Interfaces
    "interfaces_brief":     "display interface brief",
    "interface_detail":     "display interface {interface}",
    "ip_interfaces":        "display ip interface brief",
    "interface_counters":   "display counters interface {interface}",
    "interface_errors":     "display counters error",
    "interface_description":"display interface description",

    # L2 Switching
    "vlan_table":           "display vlan",
    "mac_table":            "display mac-address",
    "mac_table_vlan":       "display mac-address vlan {vlan}",
    "mac_table_interface":  "display mac-address interface {interface}",
    "stp_brief":            "display stp brief",

    # LAG / Eth-Trunk
    "lag_summary":          "display eth-trunk",
    "lag_detail":           "display eth-trunk {trunk_id}",
    "lag_interface":        "display interface eth-trunk {trunk_id}",
    "lacp_brief":           "display lacp brief",

    # OSPF
    "ospf_neighbors":       "display ospf peer brief",
    "ospf_neighbors_detail":"display ospf peer",
    "ospf_routing":         "display ospf routing",
    "ospf_interfaces":      "display ospf interface",
    "ospf_lsdb":            "display ospf lsdb",

    # BGP
    "bgp_peers":            "display bgp peer",
    "bgp_peers_verbose":    "display bgp peer verbose",
    "bgp_routes":           "display bgp routing-table",
    "bgp_route_detail":     "display bgp routing-table {prefix}",
    "bgp_vpnv4_routes":    "display bgp vpnv4 routing-table",
    "bgp_advertised":       "display bgp routing-table peer {peer} advertised-routes",
    "bgp_received":         "display bgp routing-table peer {peer} received-routes",

    # IP Routing
    "routing_table":        "display ip routing-table",
    "routing_table_vrf":    "display ip routing-table vpn-instance {vrf}",
    "routing_table_proto":  "display ip routing-table protocol {protocol}",
    "fib":                  "display fib",

    # MPLS
    "mpls_lsp":             "display mpls lsp",
    "mpls_lsp_verbose":     "display mpls lsp verbose",
    "mpls_ldp_session":     "display mpls ldp session",
    "mpls_ldp_session_verbose": "display mpls ldp session verbose",
    "mpls_ldp_peer":        "display mpls ldp peer",
    "mpls_ldp_interface":   "display mpls ldp interface",
    "mpls_interface":       "display mpls interface",

    # VPN
    "vpn_instances":        "display ip vpn-instance",
    "vpn_instance_detail":  "display ip vpn-instance verbose",
    "vpn_instance_routes":  "display ip routing-table vpn-instance {vrf}",

    # VPLS
    "vpls_vsi":             "display vsi",
    "vpls_vsi_detail":      "display vsi verbose",
    "vpls_connections":     "display vpls connection",

    # VPWS / VLL
    "vpws_l2vc":            "display mpls l2vc",
    "vpws_l2vc_brief":      "display mpls l2vc brief",
    "vpws_l2vpn":           "display mpls l2vpn",

    # LLDP
    "lldp_neighbors":       "display lldp neighbor",
    "lldp_neighbors_brief": "display lldp neighbor brief",
    "lldp_local":           "display lldp local",
    "lldp_statistics":      "display lldp statistics",

    # ARP
    "arp_table":            "display arp",
    "arp_table_interface":  "display arp interface {interface}",
    "arp_table_vpn":        "display arp vpn-instance {vrf}",

    # BFD
    "bfd_sessions":         "display bfd session all",

    # VRRP
    "vrrp_status":          "display vrrp brief",

    # NTP
    "ntp_status":           "display ntp-service status",
    "ntp_sessions":         "display ntp-service sessions",

    # Diagnostics
    "ping":                 "ping -c {count} {destination}",
    "ping_source":          "ping -a {source} {destination}",
    "traceroute":           "tracert {destination}",
    "ping_lsp":             "ping lsp {prefix} {mask}",
}
```

### Datacom Command Map

```python
DATACOM_COMMANDS = {
    # Device Info
    "device_info":          "show inventory",
    "running_config":       "show running-config",
    "running_config_section":"show running-config {section}",
    "cpu_usage":            "show system cpu",
    "memory_usage":         "show system memory",
    "environment":          "show environment",

    # Interfaces
    "interfaces_brief":     "show interface link",
    "interface_detail":     "show interface {type} {id}",
    "interface_counters":   "show interface {type} {id} statistics",
    "interface_utilization":"show interface utilization",

    # L2 Switching
    "vlan_table":           "show running-config dot1q",
    "mac_table":            "show mac-address-table brief",
    "mac_table_vlan":       "show mac-address-table vlan {vlan}",
    "mac_table_interface":  "show mac-address-table interface {interface}",
    "stp_brief":            "show spanning-tree brief",

    # LAG
    "lag_summary":          "show link-aggregation brief",
    "lag_members":          "show link-aggregation interfaces",
    "lag_lacp_brief":       "show link-aggregation lacp brief",
    "lag_lacp_detail":      "show link-aggregation lacp detail",
    "lag_mclag":            "show link-aggregation mc-lag",

    # OSPF
    "ospf_neighbors":       "show ip ospf neighbor brief",
    "ospf_neighbors_detail":"show ip ospf neighbor detail",
    "ospf_database":        "show ip ospf database brief",
    "ospf_interfaces":      "show ip ospf interface brief",

    # BGP
    "bgp_summary":          "show ip bgp summary",
    "bgp_peers":            "show ip bgp neighbor brief",
    "bgp_peers_detail":     "show ip bgp neighbor detail",
    "bgp_routes":           "show ip bgp route",
    "bgp_vrf_summary":      "show ip bgp vrf {vrf} summary",

    # IP Routing
    "routing_table":        "show ip route",
    "routing_table_vrf":    "show ip route vrf {vrf}",
    "routing_table_proto":  "show ip route {protocol}",
    "routing_table_summary":"show ip route summary",
    "rib":                  "show ip rib",
    "fib":                  "show ip fib brief",

    # MPLS
    "mpls_ldp_neighbors":   "show mpls ldp neighbor brief",
    "mpls_ldp_neighbors_detail": "show mpls ldp neighbor detail",
    "mpls_ldp_database":    "show mpls ldp database",
    "mpls_ldp_parameters":  "show mpls ldp parameters brief",

    # VPN
    "vpn_instances":        "show vrf",

    # VPLS
    "vpls_brief":           "show mpls l2vpn vpls brief",
    "vpls_detail":          "show mpls l2vpn vpls detail",

    # VPWS
    "vpws_brief":           "show mpls l2vpn vpws brief",
    "vpws_detail":          "show mpls l2vpn vpws detail",

    # LLDP
    "lldp_neighbors":       "show lldp neighbor",
    "lldp_neighbors_brief": "show lldp neighbor brief",
    "lldp_neighbors_detail":"show lldp neighbor detail",
    "lldp_statistics":      "show lldp statistics",

    # ARP (Host Table in Datacom)
    "arp_table":            "show ip host-table brief",
    "arp_table_vrf":        "show ip host-table vrf {vrf} brief",
    "arp_table_all":        "show ip host-table vrf all brief",

    # BFD
    "bfd_sessions":         "show bfd session brief",

    # NTP
    "ntp_status":           "show ntp",

    # Diagnostics
    "ping":                 "ping {destination} count {count}",
    "ping_source":          "ping {destination} source {source}",
    "traceroute":           "traceroute {destination}",
}
```

---

## 5. Driver Capabilities

Not all vendors support all features. Each driver declares its capabilities.

```python
HUAWEI_CAPABILITIES = {
    "interfaces": True,
    "vlans": True,
    "mac_table": True,
    "arp_table": True,
    "lag": True,
    "ospf": True,
    "bgp": True,
    "isis": True,
    "mpls": True,
    "ldp": True,
    "rsvp_te": True,
    "vpls": True,
    "vpws": True,
    "l3vpn": True,
    "lldp": True,
    "cdp": True,  # compatibility mode
    "bfd": True,
    "vrrp": True,
    "stp": True,
    "qos": True,
    "config_commit": False,  # save-based, not commit
    "json_output": False,
    "netconf": False,  # unreliable per requirements
}

DATACOM_CAPABILITIES = {
    "interfaces": True,
    "vlans": True,
    "mac_table": True,
    "arp_table": True,
    "lag": True,
    "mclag": True,
    "ospf": True,
    "ospfv3": True,
    "bgp": True,
    "isis": False,
    "mpls": True,
    "ldp": True,
    "rsvp_te": True,
    "vpls": True,
    "vpws": True,
    "l3vpn": True,
    "lldp": True,
    "cdp": False,
    "bfd": True,
    "vrrp": False,
    "stp": True,
    "qos": True,
    "config_commit": True,  # commit-based (like Junos)
    "json_output": False,   # | display json NOT supported
    "csv_output": True,     # | csv supported
    "netconf": True,        # partial support
}
```

---

## 6. Session Properties

| Property | Huawei VRP | Datacom DmOS |
|----------|-----------|--------------|
| CLI Prefix | `display` | `show` |
| Config Entry | `system-view` | `config terminal` |
| Config Exit | `return` | `exit` |
| Commit | `save` (user view) | `commit` |
| Rollback | N/A | `commit confirmed <min>` |
| Undo Prefix | `undo` | `no` |
| Pager Disable | `screen-length 0 temporary` | `paginate false` |
| Prompt (User) | `<hostname>` | `hostname#` |
| Prompt (Config) | `[hostname]` | `hostname(config)#` |
| Interface Names | `GigabitEthernet0/0/1`, `10GE0/0/1`, `Eth-Trunk1` | `gigabit-ethernet-1/1/1`, `ten-gigabit-ethernet-1/1/1`, `lag-1` |
| Config `do` | Not needed (display works in system-view) | `do show ...` in config mode |

---

## 7. Parsing Strategy

All CLI output must be parsed to structured data. The platform uses TTP as the primary parsing engine.

### Why TTP over TextFSM?

| Feature | TTP | TextFSM |
|---------|-----|---------|
| Template syntax | Intuitive (looks like CLI output) | FSM state machine (complex) |
| Nested structures | Native support | Manual handling |
| Groups | Built-in | Not supported |
| Learning curve | Low | High |
| Performance | Good | Good |
| Python integration | Native | Native |

### Parsing Flow per Command

```
CLI Output (raw text)
    │
    ▼
Output Processor (clean)
    │
    ▼
Parser Dispatcher
    │
    ├── TTP Template exists? → Parse with TTP → Structured JSON
    │
    ├── TextFSM Template exists? → Parse with TextFSM → Structured JSON
    │
    └── No template → Return raw text + log warning
    │
    ▼
Pydantic Model Validation
    │
    ▼
Normalized Output
```

### TTP Template Examples

**Huawei — display interface brief:**
```
<group name="interfaces">
{{ name | re("\\S+") }} {{ physical_status }} {{ protocol_status }} {{ inbound_rate | ORPHRASE }} {{ outbound_rate | ORPHRASE }}
</group>
```

**Datacom — show interface link:**
```
<group name="interfaces">
{{ chassis }}/{{ slot }}/{{ port }} {{ link_status }} {{ shutdown }} {{ speed }} {{ duplex }} {{ disabled_by }} {{ blocked_by }} {{ parent_lag }}
</group>
```

**Huawei — display ospf peer brief:**
```
<group name="neighbors">
{{ router_id | IP }} {{ priority | to_int }} {{ state }} {{ neighbor_address | IP }} {{ interface }}
</group>
```

---

## 8. Normalization Layer

All vendor-specific data must be converted to the platform's normalized models (Pydantic).

**Example — Interface Normalization:**

Huawei raw:
```
GigabitEthernet0/0/1  up  up  100M
```

Datacom raw:
```
1/1/1  Up  No  1G  Full  -  -  -
```

Both become:
```json
{
    "name": "GigabitEthernet0/0/1",  // or "gigabit-ethernet-1/1/1"
    "admin_status": "up",
    "oper_status": "up",
    "speed": "1000",
    "duplex": "full",
    "type": "physical",
    "vendor_name": "GigabitEthernet0/0/1"
}
```

---

## 9. Configuration Pipeline

### Configuration Flow

```
User requests configuration change
    │
    ▼
Load Jinja2 config template for vendor
    │
    ▼
Render template with parameters
    │
    ▼
Validate rendered config (syntax check)
    │
    ▼
SSH Engine enters config mode
    │
    ├── Huawei: system-view → interface view → apply
    │
    └── Datacom: config terminal → context → apply → commit
    │
    ▼
Verify configuration (read-back)
    │
    ▼
Return result
```

### Jinja2 Config Template Example

**Huawei — Interface Configuration:**
```jinja2
system-view
interface {{ interface }}
{% if description %}
 description {{ description }}
{% endif %}
{% if ip_address %}
 ip address {{ ip_address }} {{ subnet_mask }}
{% endif %}
{% if mtu %}
 mtu {{ mtu }}
{% endif %}
{% if shutdown %}
 shutdown
{% else %}
 undo shutdown
{% endif %}
return
```

**Datacom — Interface Configuration:**
```jinja2
interface {{ interface_type }} {{ interface_id }}
{% if description %}
 description {{ description }}
{% endif %}
{% if mtu %}
 mtu {{ mtu }}
{% endif %}
{% if shutdown %}
 shutdown
{% else %}
 no shutdown
{% endif %}
```

---

## 10. Driver Factory with Vendor Auto-Detection

The Driver Factory integrates with the Vendor Resolver to support **optional vendor parameter**. When `vendor` is not provided, the system auto-detects it.

```python
from src.drivers.huawei.driver import HuaweiDriver
from src.drivers.datacom.driver import DatacomDriver
from src.discovery.vendor_resolver import VendorResolver

DRIVER_REGISTRY: dict[str, type[BaseDriver]] = {
    "huawei": HuaweiDriver,
    "datacom": DatacomDriver,
}

vendor_resolver = VendorResolver()

async def get_driver_for_device(
    device: str,
    vendor: str | None = None,
    **kwargs,
) -> BaseDriver:
    """Get the correct driver for a device, auto-detecting vendor if needed."""
    resolved_vendor = await vendor_resolver.resolve(device, vendor)
    return get_driver(resolved_vendor, **kwargs)

def get_driver(vendor: str, **kwargs) -> BaseDriver:
    """Get driver by explicit vendor name."""
    driver_class = DRIVER_REGISTRY.get(vendor.lower())
    if not driver_class:
        raise UnsupportedVendorError(f"Vendor '{vendor}' is not supported")
    return driver_class(**kwargs)
```

### Auto-Detection Flow

```
MCP Tool Call
    │
    │  device="10.0.0.1", vendor=None
    │
    ▼
get_driver_for_device(device, vendor=None)
    │
    ▼
VendorResolver.resolve(device, None)
    │
    ├─ Cache HIT → "huawei" → HuaweiDriver
    │
    └─ Cache MISS → Detection Pipeline
        │
        ├─ Banner: "SSH-2.0-HUAWEI" → "huawei"
        ├─ Prompt: "<hostname>" → "huawei"
        └─ Command: "VRP" in output → "huawei"
            │
            ▼
        Cache result → return HuaweiDriver
```

---

## 11. Adding a New Vendor

To add support for a new vendor (e.g., Cisco IOS-XR):

1. Create directory `src/drivers/cisco_iosxr/`
2. Implement `driver.py` extending `BaseDriver`
3. Define `commands.py` with CLI command map
4. Create TTP templates in `templates/`
5. Create Jinja2 config templates in `config_templates/`
6. Define `capabilities` dict
7. Register in `DRIVER_REGISTRY`
8. Add CLI output samples to `tests/fixtures/cisco_iosxr/`
9. Write TDD tests for all parsers

---

## 12. Module Structure

```
src/drivers/
├── __init__.py
├── factory.py                    # Driver factory
├── base/
│   ├── __init__.py
│   ├── base_driver.py            # Abstract base driver
│   ├── command_registry.py       # Command registration utilities
│   └── models.py                 # Shared Pydantic models
├── huawei/
│   ├── __init__.py
│   ├── driver.py                 # HuaweiDriver implementation
│   ├── commands.py               # HUAWEI_COMMANDS map
│   ├── parsers.py                # Parser dispatcher for Huawei
│   ├── capabilities.py           # HUAWEI_CAPABILITIES
│   ├── templates/                # TTP templates
│   │   ├── display_interface_brief.ttp
│   │   ├── display_ospf_peer_brief.ttp
│   │   ├── display_bgp_peer.ttp
│   │   ├── display_mpls_ldp_session.ttp
│   │   ├── display_lldp_neighbor.ttp
│   │   ├── display_eth_trunk.ttp
│   │   ├── display_ip_routing_table.ttp
│   │   ├── display_arp.ttp
│   │   ├── display_mac_address.ttp
│   │   ├── display_vsi.ttp
│   │   ├── display_mpls_l2vc.ttp
│   │   ├── display_ip_vpn_instance.ttp
│   │   └── ...
│   └── config_templates/         # Jinja2 config templates
│       ├── interface.j2
│       ├── vlan.j2
│       ├── ospf.j2
│       ├── bgp_neighbor.j2
│       └── ...
└── datacom/
    ├── __init__.py
    ├── driver.py                 # DatacomDriver implementation
    ├── commands.py               # DATACOM_COMMANDS map
    ├── parsers.py                # Parser dispatcher for Datacom
    ├── capabilities.py           # DATACOM_CAPABILITIES
    ├── templates/                # TTP templates
    │   ├── show_interface_link.ttp
    │   ├── show_ip_ospf_neighbor.ttp
    │   ├── show_ip_bgp_summary.ttp
    │   ├── show_mpls_ldp_neighbor.ttp
    │   ├── show_lldp_neighbor.ttp
    │   ├── show_link_aggregation_brief.ttp
    │   ├── show_ip_route.ttp
    │   ├── show_ip_host_table.ttp
    │   ├── show_mac_address_table.ttp
    │   ├── show_mpls_l2vpn_vpls.ttp
    │   ├── show_mpls_l2vpn_vpws.ttp
    │   └── ...
    └── config_templates/         # Jinja2 config templates
        ├── interface.j2
        ├── vlan.j2
        ├── ospf.j2
        ├── bgp_neighbor.j2
        └── ...
```
