from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .skills.base import SkillContext
from .skills.base import SkillExecutionResult


@dataclass(slots=True)
class SkillDispatcher:
    """Simple synchronous dispatcher for skill execution (MVP).

    Responsibilities:
    - Create a skill-scoped tool view
    - Execute the skill synchronously
    - Return the SkillExecutionResult
    """

    def dispatch(self, *, skill_name: str, skill: Any, query: str, selected_modalities: list[str], runtime: Any) -> SkillExecutionResult:
        # build a minimal skill-scoped tool view
        registry = runtime.registry

        class SkillToolView:
            def __init__(self, skill_name: str, registry: Any):
                self._skill = skill_name
                self._registry = registry

            def select_tools(self, modalities: list[str]) -> list[str]:
                return self._registry.select_tools_for_skill(self._skill, modalities)

            def get(self, name: str) -> Any:
                return self._registry.get_for_skill(self._skill, name)

        tool_view = SkillToolView(skill_name=skill_name, registry=registry)

        context = SkillContext(settings=runtime.settings, tool_registry=tool_view)

        result = skill.execute(query=query, selected_modalities=selected_modalities, context=context)
        if not isinstance(result, SkillExecutionResult):
            # ensure compatibility
            return SkillExecutionResult()
        return result


def build_skill_subgraph():
    """Placeholder for building a LangGraph subgraph per-skill in future.

    For MVP we execute skills synchronously via SkillDispatcher.dispatch.
    """
    raise NotImplementedError("Subgraph construction not required for MVP synchronous dispatcher")
