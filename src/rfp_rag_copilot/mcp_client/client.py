from __future__ import annotations

import asyncio
import json
import os
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SERVERS_DIR = Path(__file__).resolve().parents[1] / "mcp_servers"
SRC_DIR = Path(__file__).resolve().parents[2]
DEFAULT_SERVERS: dict[str, Path] = {
    "knowledge_server": SERVERS_DIR / "knowledge_server.py",
    "pricing_server": SERVERS_DIR / "pricing_server.py",
    "approval_server": SERVERS_DIR / "approval_server.py",
}


@dataclass
class MCPClient:
    _sessions: dict[str, ClientSession] = field(default_factory=dict)
    _contexts: dict[str, Any] = field(default_factory=dict)
    _tool_map: dict[str, tuple[str, str]] = field(default_factory=dict)

    async def connect(self, servers: dict[str, Path] | None = None) -> list[str]:
        servers = servers or DEFAULT_SERVERS
        discovered: list[str] = []

        for server_name, script in servers.items():
            module_name = f"rfp_rag_copilot.mcp_servers.{script.stem}"
            env = os.environ.copy()
            existing = env.get("PYTHONPATH", "")
            env["PYTHONPATH"] = str(SRC_DIR) if not existing else f"{SRC_DIR}{os.pathsep}{existing}"
            params = StdioServerParameters(
                command=sys.executable,
                args=["-m", module_name],
                env=env,
            )
            ctx = stdio_client(params)
            read_stream, write_stream = await ctx.__aenter__()
            self._contexts[server_name] = ctx

            session = ClientSession(read_stream, write_stream)
            await session.__aenter__()
            await session.initialize()
            self._sessions[server_name] = session

            resp = await session.list_tools()
            for tool in resp.tools:
                qname = f"{server_name}__{tool.name}"
                self._tool_map[qname] = (server_name, tool.name)
                discovered.append(qname)

        return discovered

    async def call_tool(self, qualified_name: str, args: dict[str, Any]) -> dict[str, Any]:
        route = self._tool_map.get(qualified_name)
        if not route:
            return {"error": f"Unknown tool '{qualified_name}'"}

        server, name = route
        result = await self._sessions[server].call_tool(name, args)

        texts: list[str] = []
        for item in result.content:
            text = getattr(item, "text", None)
            texts.append(text if text is not None else str(item))

        merged = "\n".join(texts)
        try:
            return json.loads(merged)
        except json.JSONDecodeError:
            return {"raw": merged}

    async def disconnect(self) -> None:
        for session in self._sessions.values():
            try:
                await session.__aexit__(None, None, None)
            except Exception:
                pass

        for ctx in self._contexts.values():
            try:
                await ctx.__aexit__(None, None, None)
            except (Exception, asyncio.CancelledError):
                pass

        self._sessions.clear()
        self._contexts.clear()
        self._tool_map.clear()
