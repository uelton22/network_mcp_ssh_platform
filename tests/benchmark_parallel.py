"""Benchmark: full parallel data collection on all accessible devices."""
from __future__ import annotations

import asyncio
import logging
import time

from src.drivers.datacom.driver import DatacomDriver
from src.drivers.huawei.driver import HuaweiDriver
from src.ssh_engine.engine import SSHEngine
from src.ssh_engine.models import Credentials

logging.basicConfig(level=logging.WARNING, format="%(name)s: %(message)s")
logging.getLogger("ttp").setLevel(logging.ERROR)

DEVICES = [
    {"host": "100.75.9.252", "vendor": "datacom", "label": "Datacom DM4770"},
    {"host": "100.75.9.254", "vendor": "datacom", "label": "Datacom DM4270"},
    {"host": "100.75.9.236", "vendor": "huawei",  "label": "Huawei S12700E"},
]

CREDS = Credentials(username="zabbix", password="N0rt3n3t@2021")


async def collect_device(device: dict, engine: SSHEngine) -> dict:
    host = device["host"]
    vendor = device["vendor"]
    label = device["label"]

    driver_cls = DatacomDriver if vendor == "datacom" else HuaweiDriver
    driver = driver_cls(host=host, ssh_engine=engine, credentials=CREDS)

    t0 = time.monotonic()
    try:
        async with driver:
            state = await driver.get_full_device_state()
        elapsed = time.monotonic() - t0

        counts = {
            "ifaces": len(state.interfaces),
            "routes": len(state.routes),
            "lags": len(state.lags),
            "ospf": len(state.ospf.neighbors) if state.ospf else 0,
            "bgp": len(state.bgp.peers) if state.bgp else 0,
            "ldp": len(state.ldp_sessions),
            "lsp": len(state.mpls_lsp),
            "lldp": len(state.lldp_neighbors),
            "arp": len(state.arp_entries),
            "mac": len(state.mac_entries),
            "vlan": len(state.vlans),
            "vpls": len(state.vpls_services),
            "vpws": len(state.vpws_services),
            "vpn": len(state.vpn_instances),
        }
        total = sum(counts.values())

        counts_str = " ".join(f"{k}={v}" for k, v in counts.items())
        print(f"  {label:<24s} {vendor:<8s} {state.device.model:<20s} {total:>5d} items [{elapsed:.2f}s]")
        print(f"    {counts_str}")

        return {"label": label, "status": "OK", "total": total, "elapsed": elapsed, "counts": counts}
    except Exception as e:
        elapsed = time.monotonic() - t0
        print(f"  {label:<24s} ERROR [{elapsed:.2f}s]: {e}")
        return {"label": label, "status": "ERROR", "total": 0, "elapsed": elapsed, "error": str(e)}


async def main():
    engine = SSHEngine()

    print("=" * 72)
    print("  BENCHMARK: get_full_device_state (paralelo)")
    print("=" * 72)

    t0 = time.monotonic()
    results = await asyncio.gather(
        *[collect_device(d, engine) for d in DEVICES],
        return_exceptions=True,
    )
    total_time = time.monotonic() - t0

    total_items = sum(r["total"] for r in results if isinstance(r, dict))
    ok_count = sum(1 for r in results if isinstance(r, dict) and r["status"] == "OK")

    print(f"\n{'='*72}")
    print(f"  {ok_count}/{len(DEVICES)} dispositivos coletados com sucesso")
    print(f"  {total_items} itens totais em {total_time:.2f}s")
    if total_items > 0 and total_time > 0:
        print(f"  Throughput: {total_items / total_time:.0f} itens/segundo")
    print(f"{'='*72}")

    zeros = []
    for r in results:
        if isinstance(r, dict) and r.get("counts"):
            for k, v in r["counts"].items():
                if v == 0:
                    zeros.append(f"{r['label']}: {k}=0")
    if zeros:
        print(f"\n  Itens vazios:")
        for z in zeros:
            print(f"    ⚠ {z}")

    await engine.shutdown()


if __name__ == "__main__":
    asyncio.run(main())
