# Development Guidelines — Network Digital Twin Platform

> Version: 1.0.0
> Last Updated: 2026-03-05

---

## 1. Language, Runtime & Environment

- **Python 3.12+** is the primary language
- Use modern Python features: `str | None`, `match/case`, `type` aliases
- **Docker is the only runtime** — never install dependencies locally
- All commands run inside Docker containers
- Package management: `pip` with `pyproject.toml` (inside Docker)

### Docker Workflow

```bash
# Start environment
docker compose up -d

# Run tests
docker compose run --rm app pytest -v

# Lint & format
docker compose run --rm app ruff check src/
docker compose run --rm app ruff format src/

# Type check
docker compose run --rm app mypy src/

# Shell access
docker compose exec app bash

# Dev mode (hot-reload)
docker compose -f docker-compose.yml -f docker-compose.dev.yml up -d
```

See [Docker Setup](../architecture/docker-setup.md) for complete documentation.

---

## 2. Project Structure

```
src/                        # All source code
  mcp_server/               # MCP protocol layer
  core/                     # Business logic (workflows, scheduler)
  ssh_engine/               # SSH connection management
  drivers/                  # Vendor-specific implementations
  parsers/                  # Parsing engine (TTP, TextFSM)
  models/                   # Pydantic data models
  cache/                    # Caching layer
  observability/            # Logging, metrics, tracing

tests/                      # All tests
  fixtures/                 # CLI output samples
  unit/                     # Unit tests
  integration/              # Integration tests

docs/                       # Documentation
```

### Module Dependency Rules

```
mcp_server → core → drivers → ssh_engine
                  → parsers
                  → models
                  → cache

Allowed:     mcp_server imports from core, models
             core imports from drivers, parsers, models, cache
             drivers imports from ssh_engine, parsers, models
             parsers imports from models
             ssh_engine is standalone (no imports from other src modules)

Forbidden:   ssh_engine importing from drivers
             models importing from any other module
             parsers importing from drivers
             Circular imports of any kind
```

---

## 3. Coding Patterns

### 3.1 Async Everything

All I/O-bound operations must be async:

```python
# Correct
async def get_interfaces(device_id: str) -> list[Interface]:
    connection = await pool.get_connection(device_id)
    output = await connection.send_command("display interface brief")
    return parse_interfaces(output)

# Wrong - blocking I/O
def get_interfaces(device_id: str) -> list[Interface]:
    connection = pool.get_connection(device_id)  # blocking!
    ...
```

### 3.2 Pydantic Models

All data structures use Pydantic:

```python
from pydantic import BaseModel, Field

class Interface(BaseModel):
    name: str
    admin_status: Literal["up", "down"]
    oper_status: Literal["up", "down"]
    speed: int | None = Field(None, description="Speed in Mbps")
    description: str | None = None
```

### 3.3 Error Handling

Use structured error types:

```python
class NetworkPlatformError(Exception):
    """Base exception for the platform."""
    pass

class SSHConnectionError(NetworkPlatformError):
    device: str
    reason: str

class CommandExecutionError(NetworkPlatformError):
    device: str
    command: str
    reason: str

class ParsingError(NetworkPlatformError):
    command: str
    vendor: str
    raw_output: str
```

### 3.4 Dependency Injection

Use constructor injection, not globals:

```python
class WorkflowEngine:
    def __init__(
        self,
        driver_factory: DriverFactory,
        cache: CacheManager,
        logger: Logger,
    ):
        self._driver_factory = driver_factory
        self._cache = cache
        self._logger = logger
```

### 3.5 Configuration

Use Pydantic Settings for configuration:

```python
from pydantic_settings import BaseSettings

class SSHEngineConfig(BaseSettings):
    max_connections_per_device: int = 2
    connection_ttl: int = 60
    default_timeout: float = 30.0
    max_retries: int = 3

    class Config:
        env_prefix = "SSH_"
```

---

## 4. Testing Strategy

### 4.1 TDD for Parsers

Every TTP template follows this workflow:

```
1. Capture CLI output → tests/fixtures/<vendor>/<command>.txt
2. Write test with expected output → tests/unit/test_parsers/
3. Create TTP template → src/drivers/<vendor>/templates/
4. Run test → verify GREEN
```

Example test structure:

```python
import pytest
from pathlib import Path

FIXTURES_DIR = Path(__file__).parent.parent.parent / "fixtures"

class TestHuaweiInterfaceBriefParser:
    def test_parse_normal_output(self):
        fixture = (FIXTURES_DIR / "huawei" / "display_interface_brief.txt").read_text()
        result = parse_huawei_interface_brief(fixture)

        assert len(result) > 0
        assert result[0].name == "GigabitEthernet0/0/1"
        assert result[0].oper_status == "up"

    def test_parse_empty_output(self):
        fixture = (FIXTURES_DIR / "huawei" / "display_interface_brief_empty.txt").read_text()
        result = parse_huawei_interface_brief(fixture)
        assert result == []

    def test_parse_single_interface(self):
        fixture = (FIXTURES_DIR / "huawei" / "display_interface_brief_single.txt").read_text()
        result = parse_huawei_interface_brief(fixture)
        assert len(result) == 1
```

### 4.2 Mocked SSH for Driver Tests

```python
import pytest
from unittest.mock import AsyncMock

@pytest.fixture
def mock_connection():
    conn = AsyncMock()
    conn.send_command = AsyncMock()
    return conn

async def test_huawei_get_interfaces(mock_connection):
    fixture = load_fixture("huawei/display_interface_brief.txt")
    mock_connection.send_command.return_value.result = fixture

    driver = HuaweiDriver(connection=mock_connection)
    interfaces = await driver.get_interfaces()

    assert len(interfaces) > 0
    mock_connection.send_command.assert_called_with(
        command="display interface brief",
        timeout_ops=15.0
    )
```

### 4.3 Test Organization

```
tests/
├── conftest.py                     # Shared fixtures
├── fixtures/
│   ├── huawei/                     # Huawei CLI output samples
│   │   ├── display_interface_brief.txt
│   │   ├── display_interface_brief_empty.txt
│   │   ├── display_ospf_peer_brief.txt
│   │   └── ...
│   └── datacom/                    # Datacom CLI output samples
│       ├── show_interface_link.txt
│       ├── show_interface_link_empty.txt
│       └── ...
├── unit/
│   ├── test_parsers/
│   │   ├── test_huawei_parsers.py
│   │   └── test_datacom_parsers.py
│   ├── test_drivers/
│   │   ├── test_huawei_driver.py
│   │   └── test_datacom_driver.py
│   ├── test_models/
│   │   └── test_data_models.py
│   └── test_ssh_engine/
│       ├── test_connection_pool.py
│       ├── test_command_executor.py
│       └── test_output_processor.py
└── integration/
    ├── test_workflows/
    └── test_mcp_tools/
```

---

## 5. Dependencies

### Core Dependencies

| Package | Purpose | Version Policy |
|---------|---------|---------------|
| `scrapli[asyncssh]` | Async SSH for network devices | Latest stable |
| `ttp` | Template Text Parser | Latest stable |
| `textfsm` | TextFSM parser (fallback) | Latest stable |
| `pydantic` | Data validation and models | v2.x |
| `pydantic-settings` | Configuration management | Latest stable |
| `mcp` | MCP Python SDK | Latest stable |
| `jinja2` | Configuration templating | Latest stable |
| `redis` | Cache and task queue | Latest stable (async) |
| `tenacity` | Retry logic | Latest stable |
| `structlog` | Structured logging | Latest stable |

### Development Dependencies

| Package | Purpose |
|---------|---------|
| `pytest` | Testing framework |
| `pytest-asyncio` | Async test support |
| `pytest-cov` | Coverage reporting |
| `ruff` | Linting and formatting |
| `mypy` | Static type checking |

---

## 6. Code Style

- **Formatter:** `ruff format` (Black-compatible)
- **Linter:** `ruff check`
- **Type checker:** `mypy --strict`
- **Line length:** 100 characters
- **Quotes:** Double quotes
- **Import order:** stdlib → third-party → local (enforced by ruff)

---

## 7. Git Workflow

### Branch Naming
```
feat/<description>     # New features
fix/<description>      # Bug fixes
refactor/<description> # Refactoring
test/<description>     # Test additions
docs/<description>     # Documentation
```

### Commit Messages
```
<type>(<scope>): <description>

feat(driver): add Huawei VPLS support
fix(parser): handle empty OSPF neighbor table
test(parser): add TTP tests for Datacom LAG
refactor(ssh): extract connection pool logic
docs(adr): add ADR-006 caching strategy
```

---

## 8. Environment Setup

### Docker (Required)

```bash
# Initial setup
cp .env.example .env
docker compose up -d --build

# Verify
docker compose ps          # All services healthy
docker compose logs app    # No errors
```

### Environment Variables (.env)

```env
# Redis
REDIS_URL=redis://redis:6379

# SSH Defaults
SSH_DEFAULT_TIMEOUT=30
SSH_MAX_RETRIES=3
SSH_CONNECTION_POOL_SIZE=100
SSH_CONNECTION_TTL=60

# Vendor Rate Limits
SSH_HUAWEI_MAX_SESSIONS=10
SSH_DATACOM_MAX_SESSIONS=20

# Logging
LOG_LEVEL=INFO
LOG_FORMAT=json

# MCP Server
MCP_TRANSPORT=stdio
MCP_SERVER_NAME=network-digital-twin

# Workers
WORKER_COUNT=1
WORKER_MAX_CONCURRENT=50
```

All configuration is via `.env` file, loaded automatically by Docker Compose. See `.env.example` for the full template.

---

## 9. Performance Guidelines

- Always use `asyncio.gather()` for independent parallel operations
- Set appropriate timeouts for every SSH command
- Enable command caching for read-only operations
- Use connection pooling — never open/close per command
- Profile parsing with large outputs before deploying
- Monitor memory usage when handling 1000+ device states
