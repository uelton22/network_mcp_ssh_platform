"""
Debug script: test each driver method individually on real devices
and log both raw CLI output and parsed results.

Usage:
    python tests/real_device_debug.py [device_index]   # 0-3 for specific device
    python tests/real_device_debug.py all               # all devices
    python tests/real_device_debug.py raw [device_index]  # raw CLI only
"""
from __future__ import annotations

import asyncio
import json
import logging
import sys
import time

from src.drivers.datacom.driver import DatacomDriver
from src.drivers.huawei.driver import HuaweiDriver
from src.ssh_engine.engine import SSHEngine
from src.ssh_engine.models import Credentials

logging.basicConfig(level=logging.WARNING)
logging.getLogger("ttp").setLevel(logging.CRITICAL)
logging.getLogger("scrapli").setLevel(logging.CRITICAL)

DEVICES = [
    {"host": "100.75.9.252",   "vendor": "datacom", "label": "Datacom DM4770"},
    {"host": "100.75.9.236",   "vendor": "huawei",  "label": "Huawei S12700E"},
    {"host": "100.76.129.255", "vendor": "datacom", "label": "Datacom DM4270"},
    {"host": "100.76.129.248", "vendor": "huawei",  "label": "Huawei S6730"},
]

CREDS = Credentials(username="zabbix", password="N0rt3n3t@2021")

# Methods callable with no arguments
METHODS_NO_ARGS = [
    "get_device_info",
    "get_interfaces",
    "get_lag_summary",
    "get_ospf_neighbors",
    "get_bgp_peers",
    "get_bgp_routes",
    "get_mpls_ldp_sessions",
    "get_lldp_neighbors",
    "get_routing_table",
    "get_arp_table",
    "get_mac_table",
    "get_vlan_table",
    "get_vpls_services",
    "get_vpws_services",
    "get_vpn_instances",
    "get_device_inventory",
]

# Datacom-only methods
DATACOM_ONLY_METHODS = [
    "get_interface_utilization",
]

# Raw commands to show CLI output (for debugging parsers)
RAW_COMMANDS: dict[str, dict[str, str]] = {
    "datacom": {
        "hostname":       "show running-config hostname",
        "platform":       "show platform",
        "interfaces":     "show interface link",
        "lag_brief":      "show link-aggregation brief",
        "lag_members":    "show link-aggregation interfaces",
        "ospf":           "show ip ospf neighbor brief",
        "bgp":            "show ip bgp summary",
        "lldp":           "show lldp neighbor brief",
        "routing":        "show ip route",
        "arp":            "show ip host-table brief",
        "mac":            "show mac-address-table",
        "inventory":      "show inventory",
        "utilization":    "show interface utilization",
    },
    "huawei": {
        "version":        "display version",
        "interfaces":     "display interface brief",
        "ip_interfaces":  "display ip interface brief",
        "lag":            "display eth-trunk",
        "ospf":           "display ospf peer brief",
        "bgp":            "display bgp peer",
        "lldp":           "display lldp neighbor brief",
        "routing":        "display ip routing-table",
        "arp":            "display arp",
        "mac":            "display mac-address",
        "ldp":            "display mpls ldp session",
    },
}


def _serialize(obj: object) -> object:
    if hasattr(obj, "model_dump"):
        return obj.model_dump()
    if isinstance(obj, list):
        return [_serialize(i) for i in obj]
    return str(obj)


async def test_raw_commands(device: dict, engine: SSHEngine) -> None:
    host = device["host"]
    vendor = device["vendor"]
    label = device["label"]

    print(f"\n{'='*70}")
    print(f"  RAW CLI: {label} ({host})")
    print(f"{'='*70}")

    init_cmd = "paginate false" if vendor == "datacom" else "screen-length 0 temporary"
    try:
        await engine.execute_command(host, vendor, init_cmd, CREDS)
    except Exception:
        pass

    for name, cmd in RAW_COMMANDS.get(vendor, {}).items():
        try:
            result = await engine.execute_command(host, vendor, cmd, CREDS)
            output = (result.raw_output or "").strip()
            lines = output.split("\n")
            print(f"\n  --- [{name}] '{cmd}' ({len(lines)} lines) ---")
            for line in lines[:40]:
                print(f"    {line}")
            if len(lines) > 40:
                print(f"    ... ({len(lines) - 40} more lines truncated)")
        except Exception as e:
            print(f"\n  --- [{name}] '{cmd}' ERROR: {e} ---")


async def test_device(device: dict, engine: SSHEngine) -> dict:
    host = device["host"]
    vendor = device["vendor"]
    label = device["label"]

    driver_cls = DatacomDriver if vendor == "datacom" else HuaweiDriver
    driver = driver_cls(host=host, ssh_engine=engine, credentials=CREDS)

    print(f"\n{'='*70}")
    print(f"  DRIVER METHODS: {label} ({host})")
    print(f"{'='*70}")

    methods = list(METHODS_NO_ARGS)
    if vendor == "datacom":
        methods += DATACOM_ONLY_METHODS

    results = {}
    async with driver:
        for method_name in methods:
            method = getattr(driver, method_name, None)
            if method is None:
                print(f"  - [{method_name}] SKIP — method not found")
                continue

            t0 = time.monotonic()
            try:
                result = await method()
                elapsed = time.monotonic() - t0

                if isinstance(result, list):
                    count = len(result)
                    status = "OK" if count > 0 else "EMPTY"
                    preview = [_serialize(r) for r in result[:2]]
                elif hasattr(result, "model_dump"):
                    count = 1
                    status = "OK"
                    preview = [result.model_dump()]
                elif isinstance(result, dict):
                    count = 1
                    status = "OK"
                    preview = [result]
                else:
                    count = 1
                    status = "OK"
                    preview = [str(result)]

                mark = "✓" if status == "OK" else "⚠"
                print(f"  {mark} [{method_name}] {status} — {count} items ({elapsed:.2f}s)")

                if status == "EMPTY":
                    print(f"    → Empty result — verify command/template for {vendor}")

                if "--verbose" in sys.argv or "-v" in sys.argv:
                    for item in preview:
                        print(f"    {json.dumps(item, default=str, indent=None)}")

                results[method_name] = {
                    "status": status,
                    "count": count,
                    "elapsed": round(elapsed, 2),
                    "preview": preview,
                }

            except Exception as e:
                elapsed = time.monotonic() - t0
                print(f"  ✗ [{method_name}] ERROR ({elapsed:.2f}s): {e}")
                results[method_name] = {
                    "status": "ERROR",
                    "count": 0,
                    "elapsed": round(elapsed, 2),
                    "error": str(e),
                }

    return results


def print_summary(all_results: dict) -> None:
    print("\n\n" + "=" * 70)
    print("  SUMMARY")
    print("=" * 70)

    total_ok = total_empty = total_error = 0

    for label, methods in all_results.items():
        ok = sum(1 for r in methods.values() if r["status"] == "OK")
        empty = sum(1 for r in methods.values() if r["status"] == "EMPTY")
        errors = sum(1 for r in methods.values() if r["status"] == "ERROR")
        total_ok += ok
        total_empty += empty
        total_error += errors

        print(f"\n  {label}:  ✓{ok} ⚠{empty} ✗{errors}")
        for m, r in methods.items():
            s = r["status"]
            c = r["count"]
            t = r["elapsed"]
            mark = "✓" if s == "OK" else ("⚠" if s == "EMPTY" else "✗")
            err = f" [{r.get('error', '')}]" if s == "ERROR" else ""
            print(f"    {mark} {m}: {s} ({c} items, {t}s){err}")

    print(f"\n  TOTAL: ✓{total_ok} OK | ⚠{total_empty} EMPTY | ✗{total_error} ERROR")


async def main() -> None:
    args = sys.argv[1:]
    run_raw = "raw" in args
    run_all = "all" in args

    # Determine which devices to test
    numeric_args = [a for a in args if a.isdigit()]
    if run_all:
        devices = DEVICES
    elif numeric_args:
        devices = [DEVICES[int(i)] for i in numeric_args if int(i) < len(DEVICES)]
    else:
        devices = DEVICES[:1]  # default: first device only

    engine = SSHEngine()
    all_results: dict = {}

    for device in devices:
        if run_raw:
            await test_raw_commands(device, engine)
        else:
            await test_raw_commands(device, engine)
            results = await test_device(device, engine)
            all_results[device["label"]] = results

    if all_results:
        print_summary(all_results)

    await engine.shutdown()


if __name__ == "__main__":
    asyncio.run(main())
