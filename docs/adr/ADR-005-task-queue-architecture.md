# ADR-005: Task Queue Architecture

**Status:** Accepted
**Date:** 2026-03-05
**Decision Makers:** Architecture Team

---

## Context

The platform must collect data from and configure thousands of network devices. Operations must be:
- Distributed across multiple worker nodes
- Prioritized (configuration > monitoring > discovery)
- Retriable on failure
- Rate-limited per vendor/device
- Observable (track job status, latency, errors)

## Decision

Implement a **Redis-based task queue** with custom async workers, rather than adopting a heavyweight framework.

### Architecture

```
Task Scheduler
    │
    ▼
Redis (Task Queue + Results)
    │
    ▼
Worker Pool (N workers)
    │
    ▼
SSH Engine → Device Drivers → Devices
```

### Task Structure

```python
class Task(BaseModel):
    id: str
    task_type: Literal["collect", "configure", "discover", "diagnostic"]
    device_id: str
    vendor: str
    command_key: str          # e.g., "interfaces_brief"
    parameters: dict = {}
    priority: int = 5         # 1=highest, 10=lowest
    max_retries: int = 3
    timeout: float = 60.0
    created_at: datetime
    status: Literal["pending", "running", "completed", "failed", "retrying"]
```

### Priority Levels

| Priority | Task Type | Example |
|----------|-----------|---------|
| 1 | Emergency config | Rollback failed change |
| 2 | Configuration | Apply interface config |
| 3 | Interactive query | MCP tool call from user |
| 5 | Monitoring | Periodic data collection |
| 8 | Discovery | Full network scan |
| 10 | Background | Topology calculation |

### Worker Design

Each worker:
- Runs as an async Python process
- Manages its own SSH Engine with connection pool
- Consumes tasks from Redis queue
- Reports results back to Redis
- Scales horizontally (add more workers for more capacity)

### Why Not Celery/RQ/Dramatiq?

| Framework | Issue |
|-----------|-------|
| Celery | Primarily sync, complex async integration |
| RQ | No async support |
| Dramatiq | Better, but still adds framework overhead |
| Custom async | Full control over SSH lifecycle, rate limiting |

The custom approach allows tight integration between the task queue and SSH Engine, particularly for:
- Connection pool sharing across tasks for the same device
- Rate limiting at the SSH level (not just task level)
- Streaming results for long-running commands

### Future Option: NATS

For very high-scale deployments (10k+ devices), NATS could replace Redis as the message broker for better throughput and lower latency.

## Rationale

- Redis is already needed for caching → no additional infrastructure
- Custom async workers integrate seamlessly with Scrapli async
- Connection pools can be shared across tasks for the same device
- Full control over retry, priority, and rate-limiting logic

## Alternatives Considered

1. **Celery + Redis:** Too heavyweight, poor async integration
2. **NATS JetStream:** Better performance but additional infrastructure
3. **RabbitMQ:** Robust but overkill for initial deployment
4. **In-process only:** Doesn't scale beyond single node

## Consequences

- Custom task queue code to maintain (~500 lines)
- Redis required for production deployment
- Workers must handle graceful shutdown (drain SSH connections)
- Task serialization/deserialization overhead (minimal with Pydantic)
