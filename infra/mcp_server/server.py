"""script-os state MCP server. stdio transport.

Read + dry-run only — no write tools. Persistence happens via the Write/Edit
tool path going through hooks. See ARCHITECTURE.md "C. Infrastructure".
"""

from __future__ import annotations

import json
import sys
from typing import Any

try:
    from mcp.server import Server
    from mcp.server.stdio import stdio_server
    from mcp.types import TextContent, Tool
except ImportError as e:  # pragma: no cover
    print(
        f"[script-os-mcp] missing dependency: {e}. "
        "Run `pip install mcp jsonschema` first.",
        file=sys.stderr,
    )
    sys.exit(1)

from infra.mcp_server.tools import TOOL_REGISTRY


server = Server("script-os-state")


@server.list_tools()
async def _list_tools() -> list[Tool]:
    return [
        Tool(
            name=name,
            description=meta["description"],
            inputSchema=meta["input_schema"],
        )
        for name, meta in TOOL_REGISTRY.items()
    ]


@server.call_tool()
async def _call_tool(name: str, arguments: dict[str, Any]) -> list[TextContent]:
    meta = TOOL_REGISTRY.get(name)
    if not meta:
        return [TextContent(type="text", text=json.dumps({"error": f"unknown tool: {name}"}, ensure_ascii=False))]
    fn = meta["fn"]
    try:
        result = fn(**(arguments or {}))
    except Exception as e:  # noqa: BLE001 — surface anything to LLM
        result = {"error": f"{type(e).__name__}: {e}"}
    return [TextContent(type="text", text=json.dumps(result, ensure_ascii=False, default=str))]


def main() -> None:
    import asyncio

    async def _run() -> None:
        async with stdio_server() as (read, write):
            await server.run(read, write, server.create_initialization_options())

    asyncio.run(_run())


if __name__ == "__main__":
    main()
