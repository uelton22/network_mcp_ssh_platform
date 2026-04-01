# ADR-003: Digital Twin Network Model

**Status:** Accepted
**Date:** 2026-03-05
**Decision Makers:** Architecture Team

---

## Context

The platform collects heterogeneous data from multiple vendor devices. This data must be:
- Normalized across vendors
- Queryable for network analysis
- Representable as a unified network model
- Usable by AI agents for reasoning about the network

## Decision

Create a **Pydantic-based normalized data model** (Digital Twin) that represents the entire network state in a vendor-agnostic format.

### Core Entities

| Entity | Description |
|--------|-------------|
| Device | Physical/virtual network device |
| Interface | Device interface (physical, virtual, loopback, LAG) |
| InterfaceCounters | Traffic statistics per interface |
| LAG | Link aggregation group with members |
| OSPFProcess | OSPF instance with areas and neighbors |
| BGPInstance | BGP AS with peers |
| MPLSConfig | MPLS/LDP configuration and sessions |
| VPLSService | Virtual Private LAN Service |
| VPWSService | Virtual Private Wire Service |
| VPNInstance | L3VPN/VRF instance |
| LLDPNeighbor | LLDP neighbor discovery |
| Route | IP routing entry |
| ARPEntry | ARP/host table entry |
| MACEntry | MAC address table entry |
| VLAN | VLAN configuration |
| Link | Physical/logical connection between devices |
| NetworkTopology | Graph of devices and links |

### DeviceState Aggregate

A complete `DeviceState` object contains all entities for a single device at a point in time. This is the primary unit of collection and caching.

### Normalization Rules

- Interface names normalized to vendor-agnostic format
- Speeds normalized to Mbps
- Statuses normalized to "up"/"down"
- Both `vendor_name` and normalized `name` are stored

## Rationale

- **Pydantic** provides runtime validation, serialization, and documentation
- **Vendor-agnostic model** allows cross-vendor network analysis
- **Complete DeviceState** enables atomic collection and caching
- **Entity granularity** allows targeted collection (full vs incremental)

## Alternatives Considered

1. **OpenConfig YANG models:** Too complex for our needs, not all vendors support
2. **Napalm getters format:** Limited entity set, not extensible
3. **Custom dict structures:** No validation, error-prone
4. **SQLAlchemy ORM models:** Too database-coupled for in-memory operations

## Consequences

- Every vendor driver must implement normalization to the unified model
- Model changes require driver updates across all vendors
- Model versioning needed as the platform evolves
- Phase 1 uses in-memory + Redis; Phase 2 adds PostgreSQL persistence
