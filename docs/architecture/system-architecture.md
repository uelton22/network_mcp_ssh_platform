# System Architecture — Network Digital Twin Platform

> Version: 1.1.0
> Status: Draft
> Last Updated: 2026-03-06

---

## 1. Vision

The Network Digital Twin Platform is an enterprise-grade network automation system designed for large ISP and Telecom environments. It provides:

- Unified multi-vendor CLI automation (Huawei VRP, Datacom DmOS)
- Structured data extraction from network devices
- A normalized, vendor-agnostic Digital Twin model of the entire network
- Safe configuration automation with commit/rollback capabilities
- MCP (Model Context Protocol) interface for AI agents, scripts, and external systems

The platform is designed to scale to **thousands of devices** with parallel SSH execution, distributed workers, intelligent caching, and fault tolerance.

---

## 2. High-Level Architecture

```
                 ┌─────────────────────────────────────┐
                 │              CLIENTS                 │
                 │                                      │
                 │   AI Chat  │  Python  │  Go  │  CLI  │
                 │   LangGraph │ OpenClaw │ REST │ Cron  │
                 └──────────────────┬───────────────────┘
                                    │
                                    │ MCP Protocol (stdio / SSE)
                                    │
                 ┌──────────────────▼───────────────────┐
                 │           MCP SERVER                  │
                 │                                       │
                 │  ┌─────────┐  ┌──────────────────┐   │
                 │  │  Tools  │  │  Resource Layer   │   │
                 │  │ Registry│  │  (Digital Twin)   │   │
                 │  └────┬────┘  └────────┬─────────┘   │
                 └───────┼────────────────┼─────────────┘
                         │                │
              ┌──────────▼──────────┐     │
              │  VENDOR RESOLVER    │     │
              │                     │     │
              │  vendor=None?       │     │
              │  ├─ Cache lookup    │     │
              │  ├─ Banner detect   │     │
              │  ├─ Prompt detect   │     │
              │  └─ Cmd fingerprint │     │
              └──────────┬──────────┘     │
                         │ vendor         │
              ┌──────────▼──────────┐     │
              │  WORKFLOW ENGINE     │     │
              │                     │     │
              │  Task Orchestration │     │
              │  Command Pipelines  │     │
              │  Parallel Execution │     │
              └──────────┬──────────┘     │
                         │                │
              ┌──────────▼──────────────────────────────┐
              │            TASK QUEUE                     │
              │                                          │
              │  Redis + Task Scheduler                  │
              │  Job Prioritization │ Retry │ DLQ        │
              └──────────┬───────────────────────────────┘
                         │
          ┌──────────────┼──────────────┐
          │              │              │
   ┌──────▼──────┐ ┌────▼──────┐ ┌─────▼─────┐
   │  Worker #1  │ │ Worker #2 │ │ Worker #N │
   │             │ │           │ │           │
   │  SSH Engine │ │ SSH Engine│ │ SSH Engine│
   └──────┬──────┘ └─────┬────┘ └─────┬─────┘
          │               │            │
          └───────────┬───┴────────────┘
                      │
           ┌──────────▼──────────┐
           │    DEVICE DRIVERS   │
           │                     │
           │  HuaweiDriver       │
           │  DatacomDriver      │
           │  (future vendors)   │
           └──────────┬──────────┘
                      │
              ┌───────▼────────┐
              │  PARSING ENGINE│
              │                │
              │  TTP Templates │
              │  TextFSM       │
              │  JSON Native   │
              └───────┬────────┘
                      │
              ┌───────▼────────┐
              │  NORMALIZED    │
              │  DATA MODEL    │
              │  (Digital Twin)│
              └───────┬────────┘
                      │
              ┌───────▼────────┐
              │   DATA STORE   │
              │                │
              │  Redis (cache) │
              │  PostgreSQL    │
              │  (persistent)  │
              └────────────────┘
```

---

## 3. Core Components

### 3.1 MCP Server

The MCP Server is the **universal interface** of the platform. It exposes all automation capabilities as standardized MCP tools and resources.

**Responsibilities:**
- Register and expose MCP tools (get_interfaces, get_ospf_neighbors, configure_interface, etc.)
- Expose Digital Twin data as MCP resources
- Handle tool parameter validation
- Route tool calls to the Workflow Engine or directly to device drivers
- Support both stdio and SSE transports

**Key Design Decisions:**
- Tools are **stateless** — each call is independent
- Tools are **atomic** — one tool = one logical action
- Complex operations are composed via the Workflow Engine
- All tool responses follow a normalized schema

### 3.2 Vendor Discovery Engine

When a MCP tool is called **without a `vendor` parameter**, the Vendor Resolver automatically detects the device vendor through a 4-stage fallback pipeline.

**Architecture: Two Separate SSH Layers**

| Layer | Library | Purpose | Requires Driver? |
|-------|---------|---------|-----------------|
| **Discovery Layer** | Socket puro (asyncio) + AsyncSSH | Detect vendor without driver | No |
| **Automation Layer** | Scrapli (async) | Execute commands with driver | Yes |

**Detection Pipeline (fastest first):**
1. **Cache/Inventory** (~0ms) — Redis cache or inventory lookup
2. **SSH Banner via Socket** (~50-200ms) — TCP socket on port 22, read SSH banner, match fingerprint (no auth required)
3. **SSH Login + Prompt** (~1-3s) — AsyncSSH generic login, analyze prompt pattern
4. **Command Fingerprint** (~3-5s) — Execute test commands (`display version`, `show version`), analyze output

**Key Properties:**
- Socket banner is **always tried first** (fastest, no auth, no risk)
- Results are **cached in Redis** (TTL 24h) — detection runs only once per device
- Bulk detection: 1000 banners in ~3 seconds with `asyncio.gather()`
- ~99% success rate across all 4 stages

**See:** [Vendor Discovery Architecture](./vendor-discovery.md)

### 3.3 Workflow Engine

The Workflow Engine orchestrates complex, multi-step automation tasks that require chaining multiple tools.

**Responsibilities:**
- Define and execute command dependency pipelines
- Coordinate parallel device operations
- Aggregate results from multiple tool calls
- Handle workflow-level error recovery

**Example Workflow — LAG Diagnostics:**
```
get_interfaces(device) 
    → filter LAG interfaces
    → get_lag_members(device, lag) [parallel per LAG]
    → get_interface_counters(device, interface) [parallel per member]
    → calculate utilization
    → return structured result
```

### 3.4 Task Queue

Distributed task execution system for scaling to thousands of devices.

**Responsibilities:**
- Distribute tasks across worker nodes
- Job prioritization (config tasks > monitoring > discovery)
- Retry with exponential backoff
- Dead Letter Queue (DLQ) for failed tasks
- Rate limiting per vendor/device

**Technology:** Redis as broker + custom async task scheduler

### 3.5 Worker Nodes

Workers are the execution units that run SSH sessions against network devices.

**Responsibilities:**
- Execute SSH commands via the SSH Engine
- Run parsing pipeline on CLI output
- Report task status and results back to the queue
- Manage local connection pools

**Scaling Model:**
- 1 worker = ~50-100 concurrent SSH sessions
- 10 workers = 500-1000 devices
- Workers are horizontally scalable

### 3.6 SSH Engine

The most critical component — manages all SSH interactions with network devices.

**Responsibilities:**
- Connection pooling and lifecycle management
- Rate limiting per vendor (Huawei max ~10, Datacom ~20 sessions)
- CLI prompt detection and handling
- Pagination handling (disable pager on session init)
- Output cleaning (remove ANSI codes, command echo, prompts)
- Retry with reconnection on SSH failures
- Anti-lock mechanisms for interactive CLI prompts
- Timeout management per command type

**See:** [SSH Engine Architecture](./ssh-engine.md)

### 3.7 Device Drivers

Vendor-specific abstraction layer that maps normalized operations to vendor CLI commands.

**Responsibilities:**
- Command mapping (normalized operation → vendor CLI command)
- Session initialization (pager disable, terminal setup)
- Parsing strategy selection per command
- Configuration generation via Jinja2 templates
- Capability declaration per vendor/model

**Supported Vendors:**
| Vendor  | Platform | CLI Prefix | Config Mode | Pager Disable |
|---------|----------|------------|-------------|---------------|
| Huawei  | VRP      | `display`  | `system-view` | `screen-length 0 temporary` |
| Datacom | DmOS     | `show`     | `config terminal` | `paginate false` |

**See:** [Vendor Drivers Architecture](./vendor-drivers.md)

### 3.8 Parsing Engine

Converts raw CLI text output into structured JSON data.

**Parsing Priority (per command):**
1. **TTP Templates** — Primary strategy for both vendors (Datacom does NOT support `| display json` reliably)
2. **TextFSM** — Fallback for commands without TTP templates
3. **JSON Native** — Only for Datacom commands that support `| csv` with post-processing
4. **Raw Output** — Last resort, returns cleaned text

**Design:**
- Each vendor/command combination has a dedicated TTP template
- Templates are stored alongside driver code
- Templates are developed using TDD with captured CLI output samples

### 3.9 Digital Twin Model

A normalized, vendor-agnostic representation of the entire network.

**Entities:**
- Device, Interface, Link, Neighbor
- RoutingProtocol (OSPF, BGP, IS-IS)
- MPLS (LSP, LDP, RSVP-TE)
- Service (VPLS, VPWS, L3VPN)
- Topology (graph of devices and links)

**See:** [Digital Twin Model](../network-model/digital-twin-model.md)

### 3.10 Caching Layer

Reduces unnecessary CLI calls and improves response time.

**Strategies:**
- **Command Cache:** TTL-based caching of CLI command results (key = device + command, TTL = 30-120s)
- **Device State Cache:** Cached structured device state (interfaces, neighbors, etc.)
- **Topology Cache:** Cached network topology graph

**Technology:** Redis with configurable TTL per command category

### 3.11 Observability

Full visibility into platform operations.

**Components:**
- **Structured Logging:** JSON-formatted logs with correlation IDs
- **Metrics:** Prometheus-compatible metrics (commands/sec, latency, errors, retries)
- **Tracing:** OpenTelemetry distributed tracing across workers
- **Task Tracking:** Real-time task execution dashboard

**Key Metrics:**
| Metric | Description |
|--------|-------------|
| `ssh_commands_total` | Total SSH commands executed |
| `ssh_command_duration_seconds` | Command execution latency |
| `ssh_connection_pool_size` | Active connections per worker |
| `ssh_errors_total` | SSH errors by type |
| `task_queue_depth` | Pending tasks in queue |
| `parsing_duration_seconds` | Parsing pipeline latency |
| `cache_hit_ratio` | Command cache hit rate |

---

## 4. Data Flow

### 4.1 Read Operation (Data Collection)

```
Client → MCP Tool Call (e.g., get_interfaces, vendor=None)
    → MCP Server validates parameters
    → Vendor Resolver:
        → vendor provided? use it
        → Check Vendor Cache (Redis)
            → HIT: use cached vendor
            → MISS: run detection pipeline
                → Stage 1: SSH Banner (socket) → match?
                → Stage 2: SSH Login + Prompt → match?
                → Stage 3: Command Fingerprint → match?
                → Cache detected vendor (TTL 24h)
    → Check Command Cache (Redis)
        → HIT: return cached structured data
        → MISS: continue
    → Workflow Engine (if multi-step) or direct to Driver
    → Task Queue enqueues job
    → Worker picks up job
    → SSH Engine opens/reuses connection (Scrapli + detected driver)
    → Driver executes vendor-specific CLI command
    → Output Processor cleans raw output
    → Parsing Engine converts to structured JSON
    → Normalize to Digital Twin model
    → Store in cache
    → Return structured result to client
```

### 4.2 Write Operation (Configuration)

```
Client → MCP Tool Call (e.g., configure_interface)
    → MCP Server validates parameters
    → Driver generates config from Jinja2 template
    → Config validation (dry-run if supported)
    → SSH Engine opens connection
    → Driver enters config mode
        → Huawei: system-view → interface view
        → Datacom: config terminal → interface context
    → Driver sends config commands
    → Driver commits (Datacom: commit; Huawei: save)
    → Verify configuration applied
    → Update Digital Twin model
    → Return success/failure to client
```

### 4.3 Bulk Collection (Discovery/Polling)

```
Scheduler triggers bulk collection
    → Bulk Vendor Detection:
        → asyncio.gather() banner detection for all IPs (~3s for 1000 devices)
        → Fallback to SSH probe for unresolved devices
        → Cache all detected vendors
    → Generate task list (all devices × all commands)
    → Enqueue tasks with priority
    → Workers consume tasks in parallel
    → Rate limiter controls concurrent sessions per vendor
    → Results aggregated into Digital Twin
    → Topology recalculated
    → Cache refreshed
```

---

## 5. Technology Stack

| Component | Technology | Justification |
|-----------|-----------|---------------|
| Language | Python 3.12+ | Best ecosystem for network automation |
| SSH Library | Scrapli (async) | Modern, async, multi-vendor support |
| SSH Discovery | AsyncSSH + socket (asyncio) | Generic SSH for vendor detection (no driver required) |
| Parsing | TTP (primary), TextFSM (fallback) | TTP more flexible than TextFSM |
| Config Templates | Jinja2 | Industry standard for network config |
| Async Runtime | asyncio | Native Python async |
| Task Queue | Redis + custom scheduler | Simple, fast, reliable |
| Cache | Redis | TTL support, pub/sub |
| Data Validation | Pydantic v2 | Type safety, serialization |
| MCP SDK | mcp (official Python SDK) | Official protocol implementation |
| Observability | structlog + Prometheus | Structured logging + metrics |
| Testing | pytest + pytest-asyncio | TDD with async support |
| Database | PostgreSQL (future) | Persistent Digital Twin store |

---

## 6. Project Structure

```
network-mcp-platform/
│
├── src/
│   ├── mcp_server/
│   │   ├── __init__.py
│   │   ├── server.py              # MCP server entry point
│   │   ├── tools/                 # MCP tool definitions
│   │   │   ├── __init__.py
│   │   │   ├── device_tools.py    # Device info tools
│   │   │   ├── interface_tools.py # Interface tools
│   │   │   ├── routing_tools.py   # Routing protocol tools
│   │   │   ├── mpls_tools.py      # MPLS/LDP tools
│   │   │   ├── service_tools.py   # VPLS/VPWS/VPN tools
│   │   │   ├── lldp_tools.py      # LLDP/neighbor tools
│   │   │   ├── config_tools.py    # Configuration tools
│   │   │   └── diagnostic_tools.py# Ping/traceroute tools
│   │   └── resources/             # MCP resource definitions
│   │
│   ├── discovery/
│   │   ├── __init__.py
│   │   ├── vendor_resolver.py     # Main orchestrator (resolve_vendor)
│   │   ├── banner_detector.py     # Stage 1: Socket SSH banner detection
│   │   ├── prompt_detector.py     # Stage 2: AsyncSSH prompt analysis
│   │   ├── command_detector.py    # Stage 3: Command fingerprinting
│   │   ├── fingerprint_db.py      # Banner + prompt + command fingerprints
│   │   └── vendor_cache.py        # Redis vendor cache
│   │
│   ├── core/
│   │   ├── __init__.py
│   │   ├── workflow_engine.py     # Workflow orchestration
│   │   ├── task_scheduler.py      # Task scheduling
│   │   ├── task_queue.py          # Queue management
│   │   └── worker.py              # Worker process
│   │
│   ├── ssh_engine/
│   │   ├── __init__.py
│   │   ├── connection/
│   │   │   ├── manager.py         # Connection lifecycle
│   │   │   └── pool.py            # Connection pooling
│   │   ├── session/
│   │   │   ├── initializer.py     # Session setup
│   │   │   └── monitor.py         # Health monitoring
│   │   ├── command/
│   │   │   ├── executor.py        # Command execution
│   │   │   ├── retry.py           # Retry logic
│   │   │   └── timeout.py         # Timeout management
│   │   ├── cli/
│   │   │   ├── prompt_handler.py  # Prompt detection
│   │   │   ├── pager_handler.py   # Pagination handling
│   │   │   └── anti_lock.py       # CLI lock prevention
│   │   └── output/
│   │       ├── processor.py       # Output cleaning
│   │       └── stream_parser.py   # Streaming output
│   │
│   ├── drivers/
│   │   ├── __init__.py
│   │   ├── base/
│   │   │   ├── base_driver.py     # Abstract base driver
│   │   │   ├── command_registry.py# Command registration
│   │   │   └── models.py          # Shared Pydantic models
│   │   ├── huawei/
│   │   │   ├── __init__.py
│   │   │   ├── driver.py          # Huawei VRP driver
│   │   │   ├── commands.py        # Command map
│   │   │   ├── parsers.py         # Parser dispatcher
│   │   │   ├── templates/         # TTP templates
│   │   │   └── config_templates/  # Jinja2 config templates
│   │   └── datacom/
│   │       ├── __init__.py
│   │       ├── driver.py          # Datacom DmOS driver
│   │       ├── commands.py        # Command map
│   │       ├── parsers.py         # Parser dispatcher
│   │       ├── templates/         # TTP templates
│   │       └── config_templates/  # Jinja2 config templates
│   │
│   ├── parsers/
│   │   ├── __init__.py
│   │   ├── engine.py              # Parsing engine dispatcher
│   │   ├── ttp_parser.py          # TTP parsing wrapper
│   │   ├── textfsm_parser.py      # TextFSM parsing wrapper
│   │   └── json_parser.py         # JSON/CSV parsing
│   │
│   ├── models/
│   │   ├── __init__.py
│   │   ├── device.py              # Device model
│   │   ├── interface.py           # Interface model
│   │   ├── routing.py             # Routing protocol models
│   │   ├── mpls.py                # MPLS/LDP models
│   │   ├── services.py            # VPLS/VPWS/VPN models
│   │   ├── topology.py            # Topology model
│   │   └── inventory.py           # Inventory model
│   │
│   ├── cache/
│   │   ├── __init__.py
│   │   ├── command_cache.py       # Command result cache
│   │   └── state_cache.py         # Device state cache
│   │
│   └── observability/
│       ├── __init__.py
│       ├── logging.py             # Structured logging
│       ├── metrics.py             # Prometheus metrics
│       └── tracing.py             # OpenTelemetry tracing
│
├── tests/
│   ├── conftest.py
│   ├── fixtures/                  # CLI output samples
│   │   ├── huawei/
│   │   │   ├── display_interface_brief.txt
│   │   │   ├── display_ospf_peer.txt
│   │   │   ├── display_bgp_peer.txt
│   │   │   ├── display_mpls_ldp_session.txt
│   │   │   ├── display_lldp_neighbor.txt
│   │   │   └── ...
│   │   └── datacom/
│   │       ├── show_interface_link.txt
│   │       ├── show_ip_ospf_neighbor.txt
│   │       ├── show_ip_bgp_summary.txt
│   │       ├── show_mpls_ldp_neighbor.txt
│   │       ├── show_lldp_neighbor.txt
│   │       └── ...
│   ├── unit/
│   │   ├── test_parsers/          # TTP template tests
│   │   ├── test_drivers/          # Driver logic tests
│   │   ├── test_models/           # Data model tests
│   │   └── test_ssh_engine/       # SSH engine tests
│   └── integration/
│       ├── test_workflows/        # Workflow tests
│       └── test_mcp_tools/        # MCP tool tests
│
├── docs/
│   ├── architecture/
│   ├── adr/
│   ├── guidelines/
│   ├── ai-context/
│   ├── network-model/
│   └── drivers/
│
├── pyproject.toml
├── README.md
└── .env.example
```

---

## 7. Scalability Architecture

### Single Node (Development / Small ISP)
- 1 MCP Server process
- In-process worker (no Redis required)
- SQLite or in-memory cache
- Supports ~50-100 devices

### Distributed (Production / Large ISP)
- 1 MCP Server (stateless, can be replicated)
- Redis cluster for task queue + cache
- N worker nodes (each handling 50-100 sessions)
- PostgreSQL for persistent Digital Twin
- Supports 1000+ devices

### Target Performance
| Metric | Target |
|--------|--------|
| Concurrent SSH sessions | 500-1000 |
| Commands per minute | 10,000+ |
| Single command latency | < 5s (p95) |
| Bulk collection (1000 devices) | < 10 minutes |
| Cache hit ratio | > 70% |

---

## 8. Security Considerations

- All SSH credentials stored encrypted (never in plaintext)
- Per-device credential management via inventory
- MCP tools require authentication for write operations
- Configuration changes require explicit confirmation
- Audit log for all configuration changes
- Rate limiting prevents device overload
- Connection pool limits prevent SSH exhaustion

---

## 9. Future Evolution

| Phase | Capability |
|-------|-----------|
| Phase 1 | Core SSH Engine + Drivers + Basic MCP Tools |
| Phase 2 | Full Digital Twin Model + Topology Discovery |
| Phase 3 | Configuration Automation + Drift Detection |
| Phase 4 | Intent-Based Networking + Desired State |
| Phase 5 | AI-Powered Network Analysis + Remediation |
