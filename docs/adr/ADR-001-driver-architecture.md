# ADR-001: Vendor Driver Architecture

**Status:** Accepted
**Date:** 2026-03-05
**Decision Makers:** Architecture Team

---

## Context

The platform must support multiple network vendors (Huawei VRP, Datacom DmOS) with fundamentally different CLI syntaxes, prompt patterns, configuration modes, and output formats. Future vendors must be easily addable without modifying core platform code.

## Decision

Adopt a **Driver Pattern** where each vendor has an isolated driver implementation that inherits from an abstract `BaseDriver` class. All vendor-specific logic (commands, parsing, prompts, configuration) is encapsulated within the driver module.

### Architecture

```
BaseDriver (ABC)
    ├── HuaweiDriver
    └── DatacomDriver
```

### Key Aspects

1. **BaseDriver** defines the normalized interface (get_interfaces, get_bgp_peers, etc.)
2. Each driver implements vendor-specific CLI commands via **Command Registry**
3. Each driver has its own **TTP templates** for parsing
4. Each driver has its own **Jinja2 templates** for configuration generation
5. Each driver declares its **capabilities** (which features it supports)
6. A **DriverFactory** selects the correct driver based on vendor identifier

### Driver Registration

```python
DRIVER_REGISTRY = {
    "huawei": HuaweiDriver,
    "datacom": DatacomDriver,
}
```

## Rationale

- **Isolation:** Vendor changes don't affect other vendors or core code
- **Extensibility:** Adding a new vendor requires only creating a new driver module
- **Testability:** Each driver can be tested independently with captured CLI fixtures
- **Consistency:** All drivers expose the same normalized interface
- **AI-Friendly:** AI can follow a clear pattern to create new drivers

## Alternatives Considered

1. **Nornir-based approach:** Too opinionated for our MCP integration needs
2. **Single driver with vendor configs:** Would become unmaintainable with vendor differences
3. **Plugin-based dynamic loading:** Unnecessary complexity for current vendor count

## Consequences

- Each vendor requires a dedicated driver module (~500-1000 lines per driver)
- TTP templates must be created per vendor per command (TDD-driven)
- Driver authors must understand vendor CLI deeply
- Adding commands requires touching: command map + TTP template + parser + test
