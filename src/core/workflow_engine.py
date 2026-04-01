"""Workflow Engine — orchestrates multi-step network operations.

A workflow is a sequence of steps where each step can:
- Collect data from a device
- Receive data from a previous step
- Make decisions (filter/branch) based on collected data
- Pass enriched data to the next step

Usage example:

    engine = WorkflowEngine(ssh_engine, vendor_resolver, credentials)
    result = await engine.run(
        host="10.0.0.1",
        steps=[
            WorkflowStep("get_interfaces", filter_fn=lambda items: [i for i in items if i["oper_status"] == "down"]),
            WorkflowStep("get_interface_counters", foreach_field="name"),
        ]
    )
"""

from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any, Callable

logger = logging.getLogger(__name__)


@dataclass
class StepResult:
    step_name: str
    success: bool
    data: Any = None
    error: str | None = None
    duration_ms: float = 0.0


@dataclass
class WorkflowResult:
    workflow_name: str
    host: str
    success: bool
    steps: list[StepResult] = field(default_factory=list)
    summary: dict[str, Any] = field(default_factory=dict)
    collected_at: str = field(default_factory=lambda: datetime.now(tz=UTC).isoformat())

    def to_dict(self) -> dict:
        return {
            "workflow": self.workflow_name,
            "device": self.host,
            "success": self.success,
            "steps": [
                {
                    "step": s.step_name,
                    "success": s.success,
                    "data": s.data,
                    "error": s.error,
                    "duration_ms": round(s.duration_ms, 1),
                }
                for s in self.steps
            ],
            "summary": self.summary,
            "collected_at": self.collected_at,
        }


class WorkflowEngine:
    """Orchestrates multi-step workflows over network devices.

    Each workflow step calls a driver method, receives the output
    and optionally filters/transforms it before passing to the next step.
    All steps share a single persistent SSH session (one connection per workflow run).
    """

    def __init__(self, ssh_engine: Any, vendor_resolver: Any, credentials: Any) -> None:
        self._ssh = ssh_engine
        self._vendor_resolver = vendor_resolver
        self._credentials = credentials

    async def run_lag_diagnostics(self, host: str, vendor: str | None = None) -> WorkflowResult:
        """Multi-step LAG diagnostics workflow.

        Steps:
        1. Collect all LAGs and their members
        2. Identify LAGs with degraded members (members DOWN)
        3. For each degraded LAG member, collect interface counters
        4. Return consolidated diagnostic report
        """
        from src.drivers.factory import get_driver_for_device

        result = WorkflowResult(workflow_name="lag_diagnostics", host=host, success=False)
        degraded_lags: list[dict] = []
        counter_data: list[dict] = []

        try:
            driver = await get_driver_for_device(
                host=host,
                ssh_engine=self._ssh,
                credentials=self._credentials,
                vendor=vendor,
                vendor_resolver=self._vendor_resolver,
            )
            async with driver:
                # Step 1: Get LAG summary
                t0 = _now_ms()
                lags = await driver.get_lag_summary()
                step1 = StepResult(
                    step_name="get_lag_summary",
                    success=True,
                    data={"lag_count": len(lags)},
                    duration_ms=_now_ms() - t0,
                )
                result.steps.append(step1)

                # Step 2: Identify degraded LAGs (members down or LAG itself down)
                t0 = _now_ms()
                for lag in lags:
                    down_members = [
                        m for m in lag.members if m.oper_status == "down"
                    ]
                    total = len(lag.members)
                    if down_members or lag.oper_status == "down":
                        degraded_lags.append({
                            "lag_id": lag.lag_id,
                            "name": lag.name,
                            "lag_oper_status": lag.oper_status,
                            "total_members": total,
                            "down_members": [m.interface_name for m in down_members],
                            "down_count": len(down_members),
                        })
                step2 = StepResult(
                    step_name="identify_degraded_lags",
                    success=True,
                    data={"degraded_count": len(degraded_lags), "degraded_lags": degraded_lags},
                    duration_ms=_now_ms() - t0,
                )
                result.steps.append(step2)

                # Step 3: Collect counters for each down member interface
                if degraded_lags:
                    t0 = _now_ms()
                    all_down_ifaces: list[str] = []
                    for dl in degraded_lags:
                        all_down_ifaces.extend(dl["down_members"])

                    counter_tasks = [
                        driver.get_interface_counters(iface)
                        for iface in all_down_ifaces
                        if iface
                    ]
                    counters = await asyncio.gather(*counter_tasks, return_exceptions=True)
                    for iface, ctr in zip(all_down_ifaces, counters):
                        if isinstance(ctr, Exception):
                            counter_data.append({"interface": iface, "error": str(ctr)})
                        else:
                            d = ctr.model_dump()
                            counter_data.append(d)
                    step3 = StepResult(
                        step_name="get_counters_for_down_members",
                        success=True,
                        data={"interface_counters": counter_data},
                        duration_ms=_now_ms() - t0,
                    )
                    result.steps.append(step3)

            # Summary
            result.success = True
            result.summary = {
                "total_lags": len(lags),
                "degraded_lags": len(degraded_lags),
                "healthy_lags": len(lags) - len(degraded_lags),
                "down_member_interfaces": len(counter_data),
                "diagnosis": (
                    "All LAGs healthy" if not degraded_lags
                    else f"{len(degraded_lags)} LAG(s) degraded — check down members"
                ),
            }

        except Exception as ex:
            logger.exception("lag_diagnostics failed for %s", host)
            result.success = False
            result.steps.append(StepResult(
                step_name="error", success=False, error=str(ex),
            ))

        return result

    async def run_bgp_health_check(
        self,
        host: str,
        vendor: str | None = None,
        ping_down_peers: bool = True,
    ) -> WorkflowResult:
        """Multi-step BGP health check workflow.

        Steps:
        1. Collect BGP peers
        2. Identify peers NOT in Established state
        3. For each non-Established peer, ping from the device to verify reachability
        4. Return consolidated health report
        """
        from src.drivers.factory import get_driver_for_device

        result = WorkflowResult(workflow_name="bgp_health_check", host=host, success=False)
        non_established: list[dict] = []
        ping_results: list[dict] = []

        try:
            driver = await get_driver_for_device(
                host=host,
                ssh_engine=self._ssh,
                credentials=self._credentials,
                vendor=vendor,
                vendor_resolver=self._vendor_resolver,
            )
            async with driver:
                # Step 1: Get BGP peers
                t0 = _now_ms()
                peers = await driver.get_bgp_peers()
                step1 = StepResult(
                    step_name="get_bgp_peers",
                    success=True,
                    data={"peer_count": len(peers)},
                    duration_ms=_now_ms() - t0,
                )
                result.steps.append(step1)

                # Step 2: Identify non-Established peers
                t0 = _now_ms()
                for peer in peers:
                    if peer.state.lower() != "established":
                        non_established.append({
                            "peer_address": peer.peer_address,
                            "remote_as": peer.remote_as,
                            "state": peer.state,
                            "uptime": peer.uptime,
                            "address_family": peer.address_family,
                        })
                step2 = StepResult(
                    step_name="identify_non_established_peers",
                    success=True,
                    data={"non_established": non_established, "count": len(non_established)},
                    duration_ms=_now_ms() - t0,
                )
                result.steps.append(step2)

                # Step 3: Ping non-established peers (if any and enabled)
                if non_established and ping_down_peers:
                    t0 = _now_ms()
                    ping_cmd_key = "ping"
                    for peer_info in non_established:
                        peer_ip = peer_info["peer_address"]
                        try:
                            cmd = driver._commands.get(ping_cmd_key, count="3", destination=peer_ip)
                            cmd_result = await driver.run_command(cmd)
                            reachable = "success" in cmd_result.output.lower() or "bytes from" in cmd_result.output.lower()
                            ping_results.append({
                                "peer": peer_ip,
                                "reachable": reachable,
                                "output": cmd_result.output[:500],
                            })
                        except Exception as ex:
                            ping_results.append({
                                "peer": peer_ip,
                                "reachable": False,
                                "error": str(ex),
                            })
                    step3 = StepResult(
                        step_name="ping_non_established_peers",
                        success=True,
                        data={"ping_results": ping_results},
                        duration_ms=_now_ms() - t0,
                    )
                    result.steps.append(step3)

            # Summary
            established_count = len(peers) - len(non_established)
            reachable_down = sum(1 for p in ping_results if p.get("reachable"))
            unreachable_down = len(ping_results) - reachable_down

            result.success = True
            result.summary = {
                "total_peers": len(peers),
                "established": established_count,
                "non_established": len(non_established),
                "down_peers_reachable": reachable_down,
                "down_peers_unreachable": unreachable_down,
                "diagnosis": _bgp_diagnosis(len(peers), len(non_established), unreachable_down),
            }

        except Exception as ex:
            logger.exception("bgp_health_check failed for %s", host)
            result.success = False
            result.steps.append(StepResult(
                step_name="error", success=False, error=str(ex),
            ))

        return result

    async def run_interface_diagnostics(
        self,
        host: str,
        interface: str,
        vendor: str | None = None,
    ) -> WorkflowResult:
        """Multi-step interface diagnostics workflow.

        Steps:
        1. Get interface detail (status, speed, MTU, IP, MAC)
        2. Get interface traffic counters (errors, discards, utilization)
        3. Get LLDP neighbor on this interface (physical connectivity)
        4. Check OSPF neighbors using this interface
        5. Return consolidated diagnostic report
        """
        from src.drivers.factory import get_driver_for_device

        result = WorkflowResult(
            workflow_name="interface_diagnostics", host=host, success=False,
        )

        try:
            driver = await get_driver_for_device(
                host=host,
                ssh_engine=self._ssh,
                credentials=self._credentials,
                vendor=vendor,
                vendor_resolver=self._vendor_resolver,
            )
            async with driver:
                # Steps 1+2+3+4 run in parallel for speed
                t0 = _now_ms()
                iface_detail, counters, all_lldp, ospf_nbrs = await asyncio.gather(
                    driver.get_interface_detail(interface),
                    driver.get_interface_counters(interface),
                    driver.get_lldp_neighbors(),
                    driver.get_ospf_neighbors(),
                    return_exceptions=True,
                )
                elapsed = _now_ms() - t0

                # Step 1: Interface detail
                if isinstance(iface_detail, Exception):
                    result.steps.append(StepResult(
                        step_name="get_interface_detail", success=False, error=str(iface_detail),
                    ))
                    iface_data: dict = {}
                else:
                    iface_data = iface_detail.model_dump()
                    result.steps.append(StepResult(
                        step_name="get_interface_detail", success=True,
                        data=iface_data, duration_ms=elapsed,
                    ))

                # Step 2: Counters
                if isinstance(counters, Exception):
                    result.steps.append(StepResult(
                        step_name="get_interface_counters", success=False, error=str(counters),
                    ))
                    counters_data: dict = {}
                else:
                    counters_data = counters.model_dump()
                    result.steps.append(StepResult(
                        step_name="get_interface_counters", success=True,
                        data=counters_data, duration_ms=elapsed,
                    ))

                # Step 3: LLDP neighbor on this interface
                lldp_on_iface: list[dict] = []
                if not isinstance(all_lldp, Exception):
                    lldp_on_iface = [
                        n.model_dump() for n in all_lldp
                        if interface.lower() in n.local_interface.lower()
                    ]
                result.steps.append(StepResult(
                    step_name="get_lldp_neighbor",
                    success=not isinstance(all_lldp, Exception),
                    data={"lldp_neighbors": lldp_on_iface},
                    error=str(all_lldp) if isinstance(all_lldp, Exception) else None,
                    duration_ms=elapsed,
                ))

                # Step 4: OSPF neighbors on this interface
                ospf_on_iface: list[dict] = []
                if not isinstance(ospf_nbrs, Exception):
                    ospf_on_iface = [
                        n.model_dump() for n in ospf_nbrs
                        if interface.lower() in n.interface.lower()
                    ]
                result.steps.append(StepResult(
                    step_name="get_ospf_neighbors_on_interface",
                    success=not isinstance(ospf_nbrs, Exception),
                    data={"ospf_neighbors": ospf_on_iface},
                    error=str(ospf_nbrs) if isinstance(ospf_nbrs, Exception) else None,
                    duration_ms=elapsed,
                ))

            # Build summary
            admin_st = iface_data.get("admin_status", "unknown")
            oper_st = iface_data.get("oper_status", "unknown")
            in_err = counters_data.get("in_errors", 0)
            out_err = counters_data.get("out_errors", 0)

            result.success = True
            result.summary = {
                "interface": interface,
                "admin_status": admin_st,
                "oper_status": oper_st,
                "in_errors": in_err,
                "out_errors": out_err,
                "lldp_neighbor": lldp_on_iface[0]["remote_device"] if lldp_on_iface else None,
                "ospf_neighbors_count": len(ospf_on_iface),
                "diagnosis": _iface_diagnosis(admin_st, oper_st, in_err, out_err, lldp_on_iface),
            }

        except Exception as ex:
            logger.exception("interface_diagnostics failed for %s %s", host, interface)
            result.success = False
            result.steps.append(StepResult(
                step_name="error", success=False, error=str(ex),
            ))

        return result


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _now_ms() -> float:
    return datetime.now(tz=UTC).timestamp() * 1000


def _bgp_diagnosis(total: int, non_est: int, unreachable: int) -> str:
    if non_est == 0:
        return "All BGP peers established — healthy"
    if unreachable > 0:
        return (
            f"{non_est} peer(s) not established — "
            f"{unreachable} unreachable (possible routing/firewall issue)"
        )
    return f"{non_est} peer(s) not established but reachable — check BGP config/timers"


def _iface_diagnosis(
    admin: str, oper: str, in_err: int, out_err: int, lldp: list,
) -> str:
    if admin == "down":
        return "Interface administratively shutdown"
    if oper == "down":
        return "Interface physically down — check cable/transceiver/remote end"
    issues = []
    if in_err > 0:
        issues.append(f"{in_err} input errors (CRC/framing)")
    if out_err > 0:
        issues.append(f"{out_err} output errors (congestion/buffer)")
    if not lldp:
        issues.append("no LLDP neighbor detected")
    if issues:
        return "Interface up but with issues: " + ", ".join(issues)
    return "Interface healthy — up, no errors, LLDP neighbor present"
