"""Test MCP tools via SSE transport using the official MCP client SDK."""
from __future__ import annotations

import asyncio
import json
import sys

from mcp import ClientSession
from mcp.client.sse import sse_client

MCP_URL = "http://127.0.0.1:8010/sse"

DEVICE = "100.75.9.252"
DEVICES = ["100.75.9.236", "100.75.9.252"]
CREDS = {"username": "zabbix", "password": "N0rt3n3t@2021"}


def pretty(data: dict) -> str:
    return json.dumps(data, indent=2, default=str, ensure_ascii=False)


def build_args(tool_name: str, tools_list, device: str | None, extra_args: dict) -> dict:
    """Build the arguments dict, using 'devices' (list) or 'device' (str) based on tool schema."""
    # Find the tool schema
    schema = None
    for t in tools_list:
        if t.name == tool_name:
            schema = t.inputSchema if hasattr(t, "inputSchema") else {}
            break

    properties = (schema or {}).get("properties", {})

    if "devices" in properties:
        # Tool expects a list of devices — use DEVICES default if no override given
        if device is None:
            devices_list = DEVICES
        elif isinstance(device, list):
            devices_list = device
        else:
            devices_list = [d.strip() for d in device.split(",") if d.strip()]
        return {"devices": devices_list, **CREDS, **extra_args}
    else:
        # Tool expects a single device — use DEVICE default
        raw = device if device is not None else DEVICE
        single = raw[0] if isinstance(raw, list) else raw.split(",")[0].strip()
        return {"device": single, **CREDS, **extra_args}


async def main():
    tool_name = sys.argv[1] if len(sys.argv) > 1 else "get_vpn_instances"
    extra_args: dict = {}

    if len(sys.argv) > 2:
        for arg in sys.argv[2:]:
            k, v = arg.split("=", 1)
            extra_args[k] = v

    # None means "use the appropriate default (DEVICE or DEVICES) based on tool schema"
    device = extra_args.pop("device", None)

    print(f"{'='*60}")
    print(f"  MCP Client Test")
    print(f"  Server: {MCP_URL}")
    print(f"  Tool:   {tool_name}")
    print(f"  Device: {device or '(default)'}")
    if extra_args:
        print(f"  Extra:  {extra_args}")
    print(f"{'='*60}\n")

    async with sse_client(MCP_URL) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()

            print("1. Listando tools disponíveis...")
            tools_result = await session.list_tools()
            print(f"   {len(tools_result.tools)} tools registradas:\n")
            for t in sorted(tools_result.tools, key=lambda x: x.name):
                print(f"   - {t.name}")

            print(f"\n2. Chamando tool '{tool_name}'...")
            args = build_args(tool_name, tools_result.tools, device, extra_args)
            result = await session.call_tool(tool_name, arguments=args)

            print(f"\n3. Resultado:")
            for content in result.content:
                if hasattr(content, "text"):
                    try:
                        data = json.loads(content.text)
                        print(pretty(data))
                    except json.JSONDecodeError:
                        print(content.text)
                else:
                    print(content)

    print(f"\n{'='*60}")
    print("  Teste concluído com sucesso!")
    print(f"{'='*60}")


if __name__ == "__main__":
    asyncio.run(main())
