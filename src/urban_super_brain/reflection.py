from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(slots=True)
class ReflectionEngine:
    def evaluate(
        self,
        *,
        query: str,
        answer: str,
        selected_tools: list[str],
        evidence_count: int,
        warnings: list[str],
    ) -> dict[str, Any]:
        traceability_score = min(1.0, evidence_count / 3)
        tool_diversity_score = min(1.0, len(selected_tools) / 4)
        compliance_score = 0.5 if warnings else 1.0

        next_actions: list[str] = []
        if evidence_count == 0:
            next_actions.append("增加召回范围并启用更多元数据过滤条件")
        if not selected_tools:
            next_actions.append("优化工具选择策略，避免空工具集")
        if warnings:
            next_actions.append("对输出模板增加更严格的敏感字段脱敏")

        return {
            "query": query,
            "answer_length": len(answer),
            "traceability_score": round(traceability_score, 3),
            "tool_diversity_score": round(tool_diversity_score, 3),
            "compliance_score": round(compliance_score, 3),
            "next_actions": next_actions,
        }
