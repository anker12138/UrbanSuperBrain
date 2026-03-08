from __future__ import annotations

from typing import Any, TypedDict

from .models import AnalysisResult, ComplianceDecision, EvidenceItem


class AgentState(TypedDict, total=False):
    user_id: str
    session_id: str
    query: str
    intent: str
    subtasks: list[dict[str, Any]]
    selected_modalities: list[str]
    selected_tools: list[str]
    selected_skill: str
    evidence: list[EvidenceItem]
    analysis_results: list[AnalysisResult]
    skill_diagnostics: dict[str, Any]
    answer: str
    compliance: ComplianceDecision
    warnings: list[str]
    short_term_memory: dict[str, Any]
    long_term_memory_hits: list[dict[str, Any]]
    metrics: dict[str, Any]
