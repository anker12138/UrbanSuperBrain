from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Protocol


class MCPClient(Protocol):
    def call_tool(self, tool_name: str, payload: dict[str, Any]) -> dict[str, Any]:
        ...


@dataclass(slots=True)
class MCPToolAdapter:
    client: MCPClient
    tool_name: str

    def invoke(self, payload: dict[str, Any]) -> dict[str, Any]:
        return self.client.call_tool(self.tool_name, payload)
