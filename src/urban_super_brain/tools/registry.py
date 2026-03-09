from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True)
class ToolRegistry:
    tools: dict[str, Any] = field(default_factory=dict)
    modality_to_tools: dict[str, list[str]] = field(default_factory=dict)
    skill_to_tools: dict[str, list[str]] = field(default_factory=dict)

    def register(self, name: str, tool: Any, modalities: list[str] | None = None) -> None:
        self.tools[name] = tool
        for modality in modalities or []:
            self.modality_to_tools.setdefault(modality, []).append(name)

    def register_for_skill(self, skill_name: str, name: str, tool: Any, modalities: list[str] | None = None) -> None:
        """Register a tool scoped to a specific skill. Skill-scoped tools override or extend global tools for that skill."""
        # register globally so it can still be referenced, but also record mapping
        self.tools[name] = tool
        self.skill_to_tools.setdefault(skill_name, []).append(name)
        for modality in modalities or []:
            self.modality_to_tools.setdefault(modality, []).append(name)

    def select_tools(self, modalities: list[str]) -> list[str]:
        selected: set[str] = set()
        for modality in modalities:
            selected.update(self.modality_to_tools.get(modality, []))
        return sorted(selected)

    def select_tools_for_skill(self, skill_name: str, modalities: list[str]) -> list[str]:
        """Select tools considering skill-scoped tools first, then global by modality."""
        selected: list[str] = []
        # add skill-scoped tools
        for name in self.skill_to_tools.get(skill_name, []):
            # optional modality filtering
            selected.append(name)

        # then add modality-matched global tools (avoid duplicates)
        for modality in modalities:
            for name in self.modality_to_tools.get(modality, []):
                if name not in selected:
                    selected.append(name)

        return sorted(selected)

    def get(self, name: str) -> Any:
        return self.tools[name]

    def get_for_skill(self, skill_name: str, name: str) -> Any:
        """Get a tool with awareness of skill scope. If the named tool exists, return it; otherwise raise KeyError."""
        # simple behavior: return by name (skill-scoped registration registers globally)
        return self.get(name)
