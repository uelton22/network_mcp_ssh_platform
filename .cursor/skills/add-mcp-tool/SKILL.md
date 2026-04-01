---
name: add-mcp-tool
description: Add a new MCP tool to the platform. Use when creating MCP tools, exposing new capabilities via MCP, or when the user asks to add a tool for collecting or configuring network data.
---

# Add MCP Tool

## Steps

1. **Identify category** — which file in `src/mcp_server/tools/`:
   - `device_tools.py` — device info, config, status
   - `interface_tools.py` — interfaces, counters, utilization
   - `routing_tools.py` — OSPF, BGP, routing table
   - `mpls_tools.py` — MPLS, LDP
   - `service_tools.py` — VPLS, VPWS, VPN
   - `lldp_tools.py` — LLDP neighbors
   - `config_tools.py` — configuration write operations
   - `diagnostic_tools.py` — ping, traceroute

2. **Define tool function:**
   ```python
   @server.tool()
   async def get_ospf_neighbors(device: str) -> list[dict]:
       """Retrieve OSPF neighbor adjacencies from a network device."""
       driver = await get_driver_for_device(device)
       neighbors = await driver.get_ospf_neighbors()
       return [n.model_dump() for n in neighbors]
   ```

3. **Ensure driver method exists** in `BaseDriver` and vendor implementations.

4. **Write integration test:**
   ```python
   async def test_get_ospf_neighbors(mock_driver):
       result = await get_ospf_neighbors("test-device")
       assert isinstance(result, list)
   ```

## Tool Design Rules
- One tool = one logical action
- Stateless — no state between calls
- Return Pydantic-serialized JSON
- Clear docstring for AI and humans
- Validate all parameters

## Reference
- See `docs/architecture/mcp-tools.md` for complete tool catalog (77 tools)
