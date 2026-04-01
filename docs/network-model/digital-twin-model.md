# Digital Twin Network Model

> Version: 1.0.0
> Status: Draft
> Last Updated: 2026-03-05

---

## 1. Overview

The Digital Twin is a **normalized, vendor-agnostic representation** of the entire network. It converts heterogeneous CLI data from multiple vendors (Huawei VRP, Datacom DmOS) into a unified data model that enables:

- Network-wide visibility
- Topology discovery and visualization
- Configuration drift detection
- Service impact analysis
- AI-powered network reasoning

---

## 2. Entity Relationship Diagram

```
                    ┌───────────────┐
                    │   Inventory   │
                    │   (Device)    │
                    └───────┬───────┘
                            │
          ┌─────────────────┼─────────────────┐
          │                 │                 │
    ┌─────▼─────┐    ┌─────▼─────┐    ┌──────▼──────┐
    │ Interface │    │  Protocol │    │   Service   │
    └─────┬─────┘    └─────┬─────┘    └──────┬──────┘
          │                │                  │
    ┌─────▼─────┐    ┌─────▼─────┐    ┌──────▼──────┐
    │   Link    │    │  Neighbor │    │   Endpoint  │
    └─────┬─────┘    └───────────┘    └─────────────┘
          │
    ┌─────▼─────┐
    │ Topology  │
    └───────────┘
```

---

## 3. Core Models (Pydantic)

### 3.1 Device

```python
class Device(BaseModel):
    id: str                          # Unique identifier
    hostname: str
    vendor: Literal["huawei", "datacom"]
    platform: str                    # "VRP", "DmOS"
    model: str                       # "S5700", "DM4610"
    firmware_version: str
    serial_number: str
    management_ip: str
    site: str | None = None
    role: str | None = None          # "core", "aggregation", "access", "pe", "p"
    cpu_usage: float | None = None
    memory_usage: float | None = None
    uptime: str | None = None
    last_collected: datetime | None = None
    status: Literal["reachable", "unreachable", "degraded"] = "reachable"
    tags: dict[str, str] = {}
```

### 3.2 Interface

```python
class Interface(BaseModel):
    device_id: str
    name: str                        # Normalized name
    vendor_name: str                 # Original vendor name (e.g., "GigabitEthernet0/0/1")
    type: Literal["physical", "virtual", "loopback", "lag", "vlanif", "tunnel", "mgmt"]
    admin_status: Literal["up", "down"]
    oper_status: Literal["up", "down", "testing"]
    speed: int | None = None         # Speed in Mbps
    duplex: Literal["full", "half", "auto"] | None = None
    mtu: int | None = None
    description: str | None = None
    mac_address: str | None = None
    ipv4_address: str | None = None
    ipv4_mask: str | None = None
    ipv6_addresses: list[str] = []
    vlan_id: int | None = None
    lag_parent: str | None = None    # Parent LAG interface
    snmp_index: int | None = None
    last_status_change: datetime | None = None
```

### 3.3 InterfaceCounters

```python
class InterfaceCounters(BaseModel):
    device_id: str
    interface_name: str
    in_octets: int = 0
    out_octets: int = 0
    in_packets: int = 0
    out_packets: int = 0
    in_errors: int = 0
    out_errors: int = 0
    in_discards: int = 0
    out_discards: int = 0
    in_broadcast: int = 0
    out_broadcast: int = 0
    in_multicast: int = 0
    out_multicast: int = 0
    in_utilization_percent: float | None = None
    out_utilization_percent: float | None = None
    collected_at: datetime
```

### 3.4 LAG (Link Aggregation Group)

```python
class LAG(BaseModel):
    device_id: str
    lag_id: str                      # "Eth-Trunk1" or "lag-1"
    name: str                        # Normalized name
    mode: Literal["static", "lacp"]
    admin_status: Literal["up", "down"]
    oper_status: Literal["up", "down"]
    members: list[LAGMember] = []
    min_active_links: int | None = None
    max_active_links: int | None = None
    load_balance: str | None = None
    description: str | None = None

class LAGMember(BaseModel):
    interface_name: str
    oper_status: Literal["up", "down"]
    aggregation_status: Literal["active", "inactive", "standby"]
    lacp_status: str | None = None
```

### 3.5 OSPF

```python
class OSPFProcess(BaseModel):
    device_id: str
    process_id: int
    router_id: str
    areas: list[OSPFArea] = []
    neighbors: list[OSPFNeighbor] = []

class OSPFArea(BaseModel):
    area_id: str
    area_type: Literal["normal", "stub", "nssa", "backbone"]
    interfaces: list[str] = []

class OSPFNeighbor(BaseModel):
    device_id: str
    neighbor_router_id: str
    neighbor_address: str
    state: str                       # "Full", "2-Way", "Init", "Down"
    priority: int
    interface: str
    area_id: str | None = None
    dead_timer: str | None = None
```

### 3.6 BGP

```python
class BGPInstance(BaseModel):
    device_id: str
    local_as: int
    router_id: str
    peers: list[BGPPeer] = []

class BGPPeer(BaseModel):
    device_id: str
    peer_address: str
    remote_as: int
    state: str                       # "Established", "Idle", "Connect", "Active", "OpenSent", "OpenConfirm"
    uptime: str | None = None
    prefixes_received: int | None = None
    prefixes_sent: int | None = None
    address_family: str = "ipv4-unicast"
    description: str | None = None
    is_route_reflector_client: bool = False
    update_source: str | None = None

class BGPRoute(BaseModel):
    prefix: str
    next_hop: str
    local_preference: int | None = None
    med: int | None = None
    as_path: str | None = None
    origin: str | None = None
    community: list[str] = []
    best: bool = False
    status: str | None = None
```

### 3.7 MPLS

```python
class MPLSConfig(BaseModel):
    device_id: str
    lsr_id: str
    enabled: bool = True
    interfaces: list[str] = []

class LDPSession(BaseModel):
    device_id: str
    peer_address: str
    peer_lsr_id: str
    state: str                       # "Operational", "Non-existent"
    session_type: Literal["basic", "targeted"]
    uptime: str | None = None
    keepalive_timer: int | None = None

class MPLSLSP(BaseModel):
    device_id: str
    destination: str
    nexthop: str
    in_label: str | None = None
    out_label: str | None = None
    tunnel_id: str | None = None
    lsp_type: Literal["ldp", "rsvp-te", "static"]
    status: str | None = None
```

### 3.8 VPLS Service

```python
class VPLSService(BaseModel):
    device_id: str
    service_name: str
    service_id: str | None = None
    signaling: Literal["ldp", "bgp"]
    mtu: int | None = None
    encapsulation: Literal["ethernet", "vlan"] | None = None
    admin_status: Literal["up", "down"]
    oper_status: Literal["up", "down"]
    peers: list[VPLSPeer] = []
    access_interfaces: list[str] = []
    bridge_domain_id: int | None = None

class VPLSPeer(BaseModel):
    peer_address: str
    pw_id: int
    pw_state: str                    # "up", "down"
    pw_type: str | None = None
```

### 3.9 VPWS Service

```python
class VPWSService(BaseModel):
    device_id: str
    service_name: str
    peer_address: str
    pw_id: int
    pw_type: Literal["ethernet", "vlan"]
    admin_status: Literal["up", "down"]
    oper_status: Literal["up", "down"]
    access_interface: str
    encapsulation: str | None = None
    vlan_id: int | None = None
```

### 3.10 L3VPN Instance

```python
class VPNInstance(BaseModel):
    device_id: str
    name: str
    route_distinguisher: str
    import_targets: list[str] = []
    export_targets: list[str] = []
    interfaces: list[str] = []
    address_families: list[str] = []    # ["ipv4", "ipv6"]
    route_count: int | None = None
```

### 3.11 LLDP Neighbor

```python
class LLDPNeighbor(BaseModel):
    device_id: str
    local_interface: str
    remote_device: str               # System name of neighbor
    remote_interface: str            # Port description of neighbor
    remote_chassis_id: str | None = None
    remote_management_ip: str | None = None
    remote_system_description: str | None = None
    capabilities: list[str] = []     # ["Bridge", "Router"]
```

### 3.12 Route

```python
class Route(BaseModel):
    device_id: str
    destination: str                 # "10.0.0.0/24"
    next_hop: str
    protocol: Literal["connected", "static", "ospf", "bgp", "isis", "rip"]
    preference: int | None = None    # Administrative distance
    metric: int | None = None
    interface: str | None = None
    vrf: str = "default"
    age: str | None = None
    active: bool = True
```

### 3.13 ARP Entry

```python
class ARPEntry(BaseModel):
    device_id: str
    ip_address: str
    mac_address: str
    interface: str
    vrf: str = "default"
    entry_type: Literal["dynamic", "static", "local"]
    age: str | None = None
```

### 3.14 MAC Entry

```python
class MACEntry(BaseModel):
    device_id: str
    mac_address: str
    vlan_id: int
    interface: str
    entry_type: Literal["dynamic", "static", "blackhole"]
```

### 3.15 VLAN

```python
class VLAN(BaseModel):
    device_id: str
    vlan_id: int
    name: str | None = None
    description: str | None = None
    tagged_interfaces: list[str] = []
    untagged_interfaces: list[str] = []
    status: Literal["active", "suspended"] = "active"
```

---

## 4. Topology Model

The Topology is a graph representation of the network, built from LLDP neighbor data and interface connections.

### 4.1 Link

```python
class Link(BaseModel):
    id: str                          # Generated from device+interface pair
    source_device: str
    source_interface: str
    target_device: str
    target_interface: str
    link_type: Literal["physical", "lag", "logical"]
    speed: int | None = None         # Mbps
    status: Literal["up", "down"]
    discovered_via: Literal["lldp", "manual", "cdp"]
```

### 4.2 Topology

```python
class NetworkTopology(BaseModel):
    devices: list[Device]
    links: list[Link]
    updated_at: datetime

    def get_neighbors(self, device_id: str) -> list[str]:
        """Return list of device IDs connected to this device."""
        ...

    def get_path(self, source: str, target: str) -> list[str]:
        """Find shortest path between two devices."""
        ...

    def get_connected_component(self, device_id: str) -> list[str]:
        """Return all devices in the same connected component."""
        ...
```

---

## 5. Full Device State

A complete snapshot of a device's state at a point in time.

```python
class DeviceState(BaseModel):
    device: Device
    interfaces: list[Interface]
    interface_counters: list[InterfaceCounters]
    lags: list[LAG]
    ospf: OSPFProcess | None = None
    bgp: BGPInstance | None = None
    mpls: MPLSConfig | None = None
    ldp_sessions: list[LDPSession] = []
    mpls_lsp: list[MPLSLSP] = []
    vpls_services: list[VPLSService] = []
    vpws_services: list[VPWSService] = []
    vpn_instances: list[VPNInstance] = []
    lldp_neighbors: list[LLDPNeighbor] = []
    routes: list[Route] = []
    arp_entries: list[ARPEntry] = []
    mac_entries: list[MACEntry] = []
    vlans: list[VLAN] = []
    running_config: str | None = None
    collected_at: datetime
```

---

## 6. Data Collection Strategy

### Full Collection
Collects all data for a device. Used during initial discovery and periodic refresh.

```
full_collection(device) → DeviceState
    ├── get_device_info()
    ├── get_interfaces()
    ├── get_interface_counters() [parallel per interface]
    ├── get_lag_summary()
    ├── get_ospf_neighbors()
    ├── get_bgp_peers()
    ├── get_mpls_ldp_sessions()
    ├── get_mpls_lsp()
    ├── get_vpls_services()
    ├── get_vpws_services()
    ├── get_vpn_instances()
    ├── get_lldp_neighbors()
    ├── get_routing_table()
    ├── get_arp_table()
    ├── get_mac_table()
    ├── get_vlan_table()
    └── get_running_config()
```

### Incremental Collection
Collects only data that changes frequently. Used for monitoring.

```
incremental_collection(device) → partial DeviceState
    ├── get_interface_counters() [traffic data]
    ├── get_ospf_neighbors() [protocol state]
    ├── get_bgp_peers() [session state]
    └── get_arp_table() [host discovery]
```

---

## 7. Normalization Rules

### Interface Name Normalization

| Vendor | Raw Name | Normalized Name |
|--------|----------|-----------------|
| Huawei | `GigabitEthernet0/0/1` | `ge-0/0/1` |
| Huawei | `10GE0/0/1` | `xe-0/0/1` |
| Huawei | `40GE0/0/1` | `qe-0/0/1` |
| Huawei | `Eth-Trunk1` | `ae1` |
| Huawei | `Vlanif100` | `vlan100` |
| Huawei | `LoopBack0` | `lo0` |
| Datacom | `gigabit-ethernet-1/1/1` | `ge-1/1/1` |
| Datacom | `ten-gigabit-ethernet-1/1/1` | `xe-1/1/1` |
| Datacom | `lag-1` | `ae1` |
| Datacom | `l3-vlan100` | `vlan100` |
| Datacom | `loopback-1` | `lo1` |

Both `vendor_name` (original) and `name` (normalized) are stored.

### Speed Normalization

All speeds normalized to Mbps:

| Raw | Normalized (Mbps) |
|-----|-------------------|
| `100M` | 100 |
| `1G` | 1000 |
| `10G` | 10000 |
| `25G` | 25000 |
| `40G` | 40000 |
| `100G` | 100000 |

### Status Normalization

| Vendor | Raw Status | Normalized |
|--------|-----------|------------|
| Huawei | `up` | `up` |
| Huawei | `down` | `down` |
| Huawei | `*down` | `down` (admin down) |
| Datacom | `Up` | `up` |
| Datacom | `Down` | `down` |
| Datacom | `Shutdown` | `down` |

---

## 8. Service Model

Services represent higher-level network constructs that span multiple devices.

```python
class NetworkService(BaseModel):
    id: str
    name: str
    service_type: Literal["vpls", "vpws", "l3vpn", "internet", "p2p"]
    endpoints: list[ServiceEndpoint]
    status: Literal["active", "degraded", "down"]

class ServiceEndpoint(BaseModel):
    device_id: str
    interface: str
    vlan_id: int | None = None
    ip_address: str | None = None
    role: Literal["pe", "ce", "p"]
```

---

## 9. Storage Strategy

### Phase 1: In-Memory + Redis Cache
- All models stored in-memory as Pydantic objects
- Redis for caching command results and device states
- Suitable for up to ~500 devices

### Phase 2: PostgreSQL Persistent Store
- All models persisted in PostgreSQL with JSONB columns
- Full historical tracking of device state changes
- Topology graph queries via recursive CTEs or graph extensions
- Suitable for 1000+ devices

### Future: Graph Database (Neo4j)
- Network topology as a native graph
- Efficient path queries and impact analysis
- Service dependency tracking
