# SSH Engine Architecture

> Version: 1.1.0
> Status: Draft
> Last Updated: 2026-03-06

---

## 1. Overview

The SSH Engine is the **most critical component** of the Network Digital Twin Platform. It manages all SSH interactions with network devices, handling the complexities of multi-vendor CLI automation at scale.

### Two Separate SSH Layers

The platform uses **two distinct SSH layers** for different purposes:

| Layer | Library | Purpose | Requires Driver? |
|-------|---------|---------|-----------------|
| **Discovery Layer** | Socket puro (asyncio) + AsyncSSH | Vendor auto-detection | No |
| **Automation Layer** | Scrapli (async) | Command execution with vendor driver | Yes |

The Discovery Layer is documented in [Vendor Discovery Architecture](./vendor-discovery.md). This document covers the **Automation Layer** (Scrapli-based SSH Engine).

### Challenges Solved

The SSH Engine must solve real-world network automation challenges:
- Sessions that hang or become unresponsive
- Vendor-specific pagination (`---- More ----`)
- Commands that produce massive output (BGP routing tables)
- Different prompt patterns across vendors and device modes
- Rate limiting to prevent device overload
- Automatic reconnection on SSH failures
- Concurrent execution across hundreds of devices

---

## 2. Architecture

```
                        SSH ENGINE
                            │
            ┌───────────────┼───────────────┐
            │               │               │
     Connection         Command          Session
      Manager           Executor         Monitor
            │               │               │
            └───────┬───────┼───────┬───────┘
                    │       │       │
              ┌─────▼─────┐ │ ┌─────▼─────┐
              │Connection │ │ │  Health    │
              │   Pool    │ │ │  Checker   │
              └───────────┘ │ └───────────┘
                            │
                    ┌───────▼───────┐
                    │ Prompt Handler│
                    └───────┬───────┘
                            │
                    ┌───────▼───────┐
                    │ Pager Handler │
                    └───────┬───────┘
                            │
                    ┌───────▼───────┐
                    │  Anti-Lock    │
                    │  Mechanism    │
                    └───────┬───────┘
                            │
                    ┌───────▼───────┐
                    │    Output     │
                    │   Processor   │
                    └───────┬───────┘
                            │
                    ┌───────▼───────┐
                    │ Stream Parser │
                    └───────────────┘
```

---

## 3. Components

### 3.1 Connection Manager

Manages the lifecycle of SSH connections.

**Responsibilities:**
- Create new SSH connections via Scrapli (async)
- Validate connection health before reuse
- Handle connection failures and reconnection
- Enforce rate limits per vendor
- Track connection metadata (created_at, last_used, device_info)

**Connection Flow:**
```
Request Connection
    │
    ▼
Check Connection Pool
    │
    ├── Connection Available & Healthy → Return existing
    │
    ├── Connection Available & Stale → Reconnect → Return
    │
    └── No Connection → Check Rate Limit
                            │
                            ├── Under Limit → Create New → Initialize Session → Return
                            │
                            └── At Limit → Wait (with timeout) → Retry
```

**Rate Limiting Strategy:**

Each vendor has different SSH session limits:

| Vendor  | Max Concurrent Sessions per Device | Global Semaphore |
|---------|-------------------------------------|------------------|
| Huawei  | 5                                   | 10 per worker    |
| Datacom | 10                                  | 20 per worker    |

Implementation uses `asyncio.Semaphore` per vendor:
```python
vendor_semaphores = {
    "huawei": asyncio.Semaphore(10),
    "datacom": asyncio.Semaphore(20),
}

device_semaphores = {}  # Per-device: max 2 concurrent commands
```

### 3.2 Connection Pool

Maintains a pool of reusable SSH connections to avoid the overhead of establishing new connections.

**Pool Configuration:**
| Parameter | Default | Description |
|-----------|---------|-------------|
| `max_connections_per_device` | 2 | Maximum connections per device |
| `connection_ttl` | 60s | Maximum connection lifetime |
| `idle_timeout` | 30s | Disconnect after idle |
| `health_check_interval` | 15s | Health check frequency |
| `max_pool_size` | 100 | Total connections per worker |

**Pool Entry Structure:**
```python
@dataclass
class PooledConnection:
    device_id: str
    connection: AsyncScrapli
    created_at: datetime
    last_used: datetime
    commands_executed: int
    is_healthy: bool
    vendor: str
```

**Eviction Strategy:**
1. Connections exceeding TTL are closed
2. Idle connections exceeding idle_timeout are closed
3. Unhealthy connections are removed immediately
4. LRU eviction when pool is full

### 3.3 Session Initializer

Prepares a fresh SSH session for command execution by disabling pagination and configuring the terminal.

**Initialization Commands per Vendor:**

| Vendor | Init Commands |
|--------|--------------|
| Huawei VRP | `screen-length 0 temporary` |
| Datacom DmOS | `paginate false` |

**Initialization Flow:**
```
SSH Connection Established
    │
    ▼
Detect initial prompt → Identify vendor/mode
    │
    ▼
Send init commands (disable pager, set terminal)
    │
    ▼
Verify prompt returns to expected state
    │
    ▼
Mark session as READY
```

### 3.4 Command Executor

Sends CLI commands and captures output.

**Execution Flow:**
```
Receive command request
    │
    ▼
Acquire device semaphore (max concurrent per device)
    │
    ▼
Get connection from pool
    │
    ▼
Send command via Scrapli send_command()
    │
    ▼
Wait for prompt (with timeout)
    │
    ▼
Capture full output
    │
    ▼
Pass to Output Processor
    │
    ▼
Release device semaphore
    │
    ▼
Return cleaned output
```

**Scrapli Integration:**
```python
async def execute_command(
    connection: AsyncScrapli,
    command: str,
    timeout: float = 30.0
) -> CommandResult:
    response = await connection.send_command(
        command=command,
        timeout_ops=timeout
    )
    return CommandResult(
        command=command,
        raw_output=response.result,
        elapsed_time=response.elapsed_time,
        failed=response.failed,
    )
```

### 3.5 Prompt Handler

Detects and manages vendor-specific CLI prompts.

**Prompt Patterns:**

| Vendor | Mode | Pattern | Example |
|--------|------|---------|---------|
| Huawei | User View | `<[\w-]+>` | `<Huawei>` |
| Huawei | System View | `\[[\w-]+\]` | `[Huawei]` |
| Huawei | Interface View | `\[[\w-]+-[\w/]+\]` | `[Huawei-GE0/0/1]` |
| Datacom | Operational | `[\w-]+#` | `DmOS#` |
| Datacom | Config | `[\w-]+\(config\)#` | `DmOS(config)#` |
| Datacom | Sub-config | `[\w-]+\(config-[\w-]+\)#` | `DmOS(config-bgp-65000)#` |

**Combined Prompt Regex:**
```python
PROMPT_PATTERNS = {
    "huawei": r"[<\[][\w\-\.]+[>\]]\s*$",
    "datacom": r"[\w\-\.]+(?:\([\w\-]+\))?#\s*$",
}
```

### 3.6 Pager Handler

Handles CLI pagination for vendors that may still paginate despite session init.

**Pagination Patterns:**
| Vendor | Pager Pattern | Response |
|--------|--------------|----------|
| Huawei | `---- More ----` | Send space character |
| Datacom | `--More--` | Send space character |

**Fallback Strategy:**
If pager was not successfully disabled during session init, the handler automatically detects and responds to pagination prompts during command output capture.

### 3.7 Anti-Lock Mechanism

Prevents CLI sessions from getting stuck on interactive prompts.

**Known Interactive Prompts:**

| Vendor | Prompt | Expected Response |
|--------|--------|-------------------|
| Huawei | `Continue? [Y/N]:` | `Y` |
| Huawei | `Are you sure? [Y/N]:` | `Y` (for read ops) |
| Huawei | `Warning: ... Continue? [Y/N]:` | `N` (for safety) |
| Datacom | `Proceed? [no,yes]` | `yes` |
| Datacom | `[confirm]` | `\n` (enter) |

**Anti-Lock Flow:**
```
Output received during command execution
    │
    ▼
Check for known interactive patterns
    │
    ├── Pattern matched → Send appropriate response
    │
    └── No pattern → Continue waiting for prompt
```

**Timeout Protection:**
- Every command execution has a hard timeout
- If no prompt detected within timeout, the connection is killed and recycled
- Default timeout: 30s for show commands, 60s for config commands
- Configurable per command type via timeout_map

### 3.8 Output Processor

Cleans raw CLI output before passing to the Parsing Engine.

**Cleaning Steps:**
1. Remove command echo (first line containing the sent command)
2. Remove trailing prompt line
3. Remove ANSI escape sequences (`\x1b[...]`)
4. Remove carriage returns (`\r`)
5. Remove pagination artifacts (`---- More ----`)
6. Normalize line endings
7. Strip leading/trailing whitespace

**Example:**
```
Input (raw):
  display interface brief\r\n
  Interface  Status  Protocol\r\n
  GE0/0/1    up      up\r\n
  <Huawei>

Output (cleaned):
  Interface  Status  Protocol
  GE0/0/1    up      up
```

### 3.9 Stream Parser

Handles commands that produce very large output by processing data in chunks.

**Use Cases:**
- `display bgp routing-table` (can return 100k+ lines)
- `display ip routing-table` on large routers
- `display mac-address` on switches with many MACs

**Stream Strategy:**
```
Command starts
    │
    ▼
Read output in chunks (4KB buffer)
    │
    ▼
Check for prompt in each chunk
    │
    ├── Prompt found → Flush remaining → Complete
    │
    └── No prompt → Parse chunk incrementally → Continue reading
```

### 3.10 Retry Handler

Implements intelligent retry logic for transient failures.

**Retry Strategy:**
| Failure Type | Max Retries | Backoff | Action Before Retry |
|--------------|------------|---------|---------------------|
| SSH Connection Lost | 3 | Exponential (1s, 3s, 10s) | Reconnect |
| Command Timeout | 2 | Linear (5s, 10s) | Re-send command |
| Authentication Failure | 1 | None | Refresh credentials |
| Device Unreachable | 3 | Exponential (5s, 15s, 30s) | None |

**Implementation:**
Uses `tenacity` library for retry logic:
```python
@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=1, max=30),
    retry=retry_if_exception_type((SSHConnectionError, CommandTimeoutError)),
    before_sleep=log_retry_attempt
)
async def execute_with_retry(device, command):
    ...
```

### 3.11 Timeout Manager

Configures timeouts per command type, as different commands have vastly different execution times.

**Timeout Map:**
| Command Category | Default Timeout | Max Timeout |
|-----------------|-----------------|-------------|
| Interface commands | 15s | 30s |
| Routing table | 30s | 120s |
| BGP routing table | 60s | 300s |
| MPLS LSP table | 30s | 120s |
| Configuration commands | 30s | 60s |
| Diagnostic (ping/traceroute) | 60s | 180s |
| Full running config | 60s | 300s |

---

## 4. Connection Lifecycle

```
┌─────────┐     ┌──────────┐     ┌──────────┐     ┌────────┐
│  IDLE   │────▶│CONNECTING│────▶│  READY   │────▶│EXECUTING│
└─────────┘     └──────────┘     └──────────┘     └────────┘
                      │                │                │
                      │                │                │
                      ▼                ▼                ▼
                ┌──────────┐     ┌──────────┐     ┌────────┐
                │  FAILED  │     │  STALE   │     │ ERROR  │
                └──────────┘     └──────────┘     └────────┘
                      │                │                │
                      └────────────────┼────────────────┘
                                       │
                                       ▼
                                 ┌───────────┐
                                 │DISCONNECTED│
                                 └───────────┘
```

**States:**
| State | Description |
|-------|-------------|
| IDLE | In pool, available for use |
| CONNECTING | SSH handshake in progress |
| READY | Session initialized, waiting for commands |
| EXECUTING | Currently executing a command |
| FAILED | Connection attempt failed |
| STALE | TTL expired, needs reconnection |
| ERROR | Command execution error, needs recovery |
| DISCONNECTED | Connection closed, removed from pool |

---

## 5. Error Handling

### Error Categories

| Category | Examples | Recovery Strategy |
|----------|---------|-------------------|
| Transport | SSH connection reset, socket timeout | Reconnect + retry |
| Authentication | Invalid credentials, key rejected | Refresh credentials, alert |
| CLI | Unexpected prompt, command not found | Log + skip (don't retry) |
| Timeout | Command took too long | Increase timeout + retry |
| Device | Device busy, max sessions reached | Wait + retry with backoff |
| Parser | Failed to parse output | Return raw output + alert |

### Circuit Breaker

To prevent overwhelming a device that is consistently failing:

```
Device in CLOSED state (healthy)
    │
    ▼
Failure count reaches threshold (5 failures in 60s)
    │
    ▼
Device moves to OPEN state (all requests fail fast)
    │
    ▼
After cooldown period (30s)
    │
    ▼
Device moves to HALF-OPEN (allow 1 test request)
    │
    ├── Success → CLOSED
    │
    └── Failure → OPEN (restart cooldown)
```

---

## 6. Performance Optimization

### Connection Reuse
- Reuse SSH connections across multiple commands
- Pool connections with configurable TTL
- Reduces SSH handshake overhead (~500ms per connection)

### Command Batching
- Group multiple commands for the same device
- Execute sequentially within a single session
- Reduces connection overhead for multi-command workflows

### Parallel Execution
- Use asyncio.gather for concurrent device operations
- Respect per-vendor and per-device semaphores
- Example: collect interfaces from 100 devices in parallel

### Output Streaming
- Process large outputs incrementally
- Don't buffer entire BGP table in memory
- Parse as chunks arrive

---

## 7. Module Structure

```
src/ssh_engine/
├── __init__.py
├── connection/
│   ├── __init__.py
│   ├── manager.py          # ConnectionManager class
│   └── pool.py             # ConnectionPool class
├── session/
│   ├── __init__.py
│   ├── initializer.py      # SessionInitializer class
│   └── monitor.py          # SessionMonitor (health checks)
├── command/
│   ├── __init__.py
│   ├── executor.py          # CommandExecutor class
│   ├── retry.py             # RetryHandler with tenacity
│   └── timeout.py           # TimeoutManager class
├── cli/
│   ├── __init__.py
│   ├── prompt_handler.py    # PromptHandler class
│   ├── pager_handler.py     # PagerHandler class
│   └── anti_lock.py         # AntiLockMechanism class
└── output/
    ├── __init__.py
    ├── processor.py          # OutputProcessor class
    └── stream_parser.py      # StreamParser class
```
