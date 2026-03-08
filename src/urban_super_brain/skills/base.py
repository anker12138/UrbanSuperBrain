from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any

from ..models import AnalysisResult, EvidenceItem


@dataclass(slots=True)
class SkillExecutionResult:
    evidence: list[EvidenceItem] = field(default_factory=list)
    analysis_results: list[AnalysisResult] = field(default_factory=list)
    selected_tools: list[str] = field(default_factory=list)
    diagnostics: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class SkillContext:
    settings: Any
    tool_registry: Any


class Skill(ABC):
    name: str
    description: str

    @abstractmethod
    def score(self, *, query: str, intent: str, selected_modalities: list[str]) -> float:
        """Return a score in [0, 1] used by registry for ranking."""
        raise NotImplementedError

    @abstractmethod
    def execute(
        self,
        *,
        query: str,
        selected_modalities: list[str],
        context: SkillContext,
    ) -> SkillExecutionResult:
        raise NotImplementedError
