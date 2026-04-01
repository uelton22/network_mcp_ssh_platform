# ADR-002: SSH Engine Design

**Status:** Accepted
**Date:** 2026-03-05
**Decision Makers:** Architecture Team

---

## Context

The platform must connect to thousands of network devices via SSH, executing CLI commands and capturing structured output. Network devices have unique challenges:
- Limited concurrent SSH sessions (Huawei: ~5-10 per device)
- CLI pagination that can block sessions
- Interactive prompts that can deadlock automation
- Variable command execution times (1s for interface brief, 60s+ for BGP tables)
- Unreliable network connectivity requiring retry logic

## Decision

Build a custom **multi-layered SSH Engine** using Scrapli (async) as the SSH transport library, with the following subsystems:

| Component | Responsibility |
|-----------|---------------|
| Connection Manager | Lifecycle, rate limiting |
| Connection Pool | Reuse, TTL, eviction |
| Session Initializer | Pager disable, terminal setup |
| Command Executor | Send commands, capture output |
| Prompt Handler | Detect vendor prompts |
| Pager Handler | Handle pagination |
| Anti-Lock Mechanism | Detect interactive prompts |
| Output Processor | Clean raw output |
| Retry Handler | Exponential backoff retry |
| Timeout Manager | Per-command timeouts |

### SSH Library Choice: Scrapli

Scrapli was chosen over alternatives for:
- **Native async support** (scrapli_asyncssh)
- **Network device awareness** (prompts, privilege levels)
- **Multi-vendor support** (Huawei VRP support built-in)
- **Active maintenance** and modern Python codebase
- **Performance** (faster than Netmiko for async operations)

### Rate Limiting

Per-vendor semaphores prevent device overload:
```python
vendor_semaphores = {
    "huawei": asyncio.Semaphore(10),
    "datacom": asyncio.Semaphore(20),
}
```

Per-device semaphores limit concurrent commands:
```python
device_semaphore = asyncio.Semaphore(2)  # max 2 concurrent commands
```

### Connection Pool

- Max 2 connections per device
- TTL: 60 seconds
- Idle timeout: 30 seconds
- LRU eviction when pool is full

## Rationale

- **Scrapli** is the most modern async SSH library for network automation
- **Connection pooling** reduces SSH handshake overhead (~500ms per connection)
- **Rate limiting** prevents overwhelming devices with limited SSH capacity
- **Layered architecture** allows independent testing and replacement of each component

## Alternatives Considered

1. **Netmiko:** Synchronous, slower for 1000+ devices
2. **Paramiko raw:** Too low-level, would need to rebuild all network CLI handling
3. **AsyncSSH raw:** Missing network-specific features (prompts, pagination)
4. **Nornir:** Framework-level, too opinionated for our architecture

## Consequences

- Dependency on Scrapli library (well-maintained, MIT licensed)
- Custom pooling and rate-limiting code to maintain
- Must handle Scrapli-specific exceptions in retry logic
- Connection pool monitoring needed for production observability
