---
name: create-workflow
description: Create a multi-step automation workflow that chains multiple MCP tools. Use when building LAG diagnostics, BGP health checks, link utilization reports, or any operation that requires data from multiple commands.
---

# Create Workflow

Workflows chain multiple driver calls into a single high-level operation.

## Steps

1. **Identify the chain** — what sequence of data is needed:
   ```
   get_interfaces → filter LAGs → get_lag_members → get_counters → calculate
   ```

2. **Create workflow file** — `src/core/workflows/<name>.py`:
   ```python
   async def lag_diagnostics(device: str, lag_id: str | None = None) -> LAGDiagnostics:
       driver = await get_driver_for_device(device)

       lags = await driver.get_lag_summary()
       if lag_id:
           lags = [l for l in lags if l.lag_id == lag_id]

       results = []
       for lag in lags:
           members = await driver.get_lag_members(lag.lag_id)

           counter_tasks = [
               driver.get_interface_counters(m.interface_name)
               for m in members
           ]
           counters = await asyncio.gather(*counter_tasks)

           results.append(LAGDetail(lag=lag, members=members, counters=counters))

       return LAGDiagnostics(device=device, lags=results)
   ```

3. **Use `asyncio.gather()`** for parallel steps within the workflow.

4. **Optionally expose as MCP tool:**
   ```python
   @server.tool()
   async def lag_diagnostics(device: str, lag_id: str | None = None) -> dict:
       """Full LAG health analysis with member utilization."""
       result = await workflows.lag_diagnostics(device, lag_id)
       return result.model_dump()
   ```

## Common Workflows
- `lag_diagnostics` — LAG health with member counters
- `interface_health` — all interfaces with error rates
- `ospf_diagnostics` — OSPF neighbors + interfaces + routes
- `bgp_diagnostics` — BGP peers + route counts + session health
- `mpls_diagnostics` — LDP sessions + LSP table
- `link_utilization` — interface counters + utilization calculation
- `service_status` — VPLS/VPWS service health check
- `network_discovery` — LLDP-based topology discovery
