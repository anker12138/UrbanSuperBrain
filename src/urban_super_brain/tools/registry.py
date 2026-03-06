from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True)
class ToolRegistry:
    tools: dict[str, Any] = field(default_factory=dict)
    modality_to_tools: dict[str, list[str]] = field(default_factory=dict)

    def register(self, name: str, tool: Any, modalities: list[str] | None = None) -> None:
        self.tools[name] = tool
        for modality in modalities or []:
            self.modality_to_tools.setdefault(modality, []).append(name)

    def select_tools(self, modalities: list[str]) -> list[str]:
        selected: set[str] = set()
        for modality in modalities:
            selected.update(self.modality_to_tools.get(modality, []))
        return sorted(selected)

    def get(self, name: str) -> Any:
        return self.tools[name]
