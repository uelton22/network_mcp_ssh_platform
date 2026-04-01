from __future__ import annotations

import asyncio
from datetime import UTC, datetime

from mcp.server.fastmcp import FastMCP

from src.drivers.factory import get_driver_for_device
from src.mcp_server.dependencies import (
    get_credentials,
    get_ssh_engine,
    get_vendor_resolver,
)


def register_topology_tools(mcp: FastMCP) -> None:

    @mcp.tool()
    async def get_network_topology(
        devices: list[str],
        vendor: str | None = None,
        username: str | None = None,
        password: str | None = None,
    ) -> dict:
        """Build a network topology map by collecting LLDP neighbors from multiple devices.
        Discovers physical links between devices and returns the topology as nodes and edges.
        Accepts a list of device IPs/hostnames."""
        try:
            ssh_engine = get_ssh_engine()
            credentials = get_credentials(username, password)
            vendor_resolver = get_vendor_resolver()

            async def collect_lldp(host: str) -> tuple[str, list[dict], list[dict]]:
                """Return (host, device_info_dict, lldp_neighbors_list)."""
                try:
                    driver = await get_driver_for_device(
                        host=host,
                        ssh_engine=ssh_engine,
                        credentials=credentials,
                        vendor=vendor,
                        vendor_resolver=vendor_resolver,
                    )
                    async with driver:
                        dev_info, neighbors = await asyncio.gather(
                            driver.get_device_info(),
                            driver.get_lldp_neighbors(),
                        )
                    return (
                        host,
                        dev_info.model_dump(),
                        [n.model_dump() for n in neighbors],
                    )
                except Exception as ex:
                    return (host, {"hostname": host, "error": str(ex)}, [])

            results = await asyncio.gather(*[collect_lldp(d) for d in devices])

            # Build topology: devices as nodes, LLDP adjacencies as links
            nodes: list[dict] = []
            links: list[dict] = []
            seen_links: set[frozenset] = set()

            for host, dev_info, neighbors in results:
                nodes.append({"device": host, **dev_info})
                for nbr in neighbors:
                    remote = nbr.get("remote_device", "")
                    if not remote:
                        continue
                    link_key = frozenset([host, remote])
                    if link_key in seen_links:
                        continue
                    seen_links.add(link_key)
                    links.append({
                        "source_device": host,
                        "source_interface": nbr.get("local_interface", ""),
                        "target_device": remote,
                        "target_interface": nbr.get("remote_interface", ""),
                        "remote_chassis_id": nbr.get("remote_chassis_id"),
                        "remote_management_ip": nbr.get("remote_management_ip"),
                    })

            return {
                "devices_queried": len(devices),
                "nodes": nodes,
                "links": links,
                "link_count": len(links),
                "collected_at": datetime.now(tz=UTC).isoformat(),
            }
        except Exception as e:
            return {"error": str(e), "devices": devices}

