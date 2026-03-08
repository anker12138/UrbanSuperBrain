from __future__ import annotations

from dataclasses import dataclass, field

from .base import Skill


@dataclass(slots=True)
class SkillRegistry:
    skills: dict[str, Skill] = field(default_factory=dict)

    def register(self, skill: Skill) -> None:
        self.skills[skill.name] = skill

    def list_names(self) -> list[str]:
        return sorted(self.skills.keys())

    def choose(self, *, query: str, intent: str, selected_modalities: list[str]) -> str | None:
        best_name: str | None = None
        best_score = -1.0
        for name, skill in self.skills.items():
            score = skill.score(
                query=query,
                intent=intent,
                selected_modalities=selected_modalities,
            )
            if score > best_score:
                best_name = name
                best_score = score
        return best_name

    def get(self, name: str) -> Skill:
        return self.skills[name]
