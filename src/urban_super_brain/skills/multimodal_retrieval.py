from __future__ import annotations

from dataclasses import dataclass, field

from ..models import AnalysisRequest
from .base import Skill, SkillContext, SkillExecutionResult


@dataclass(slots=True)
class MultimodalRetrievalAnalysisSkill(Skill):
    name: str = "multimodal_retrieval_analysis"
    description: str = (
        "Coordinate coarse retrieval and fine-grained analysis across multiple modalities."
    )
    retriever_tool_name: str = "coarse_retriever"
    analyzer_tool_name: str = "raw_analysis"
    preferred_modalities: set[str] = field(
        default_factory=lambda: {
            "traffic_flow",
            "video_surveillance",
            "street_view_image",
            "satellite_remote_sensing",
            "network_traffic",
            "policy_regulation",
            "statistical_yearbook",
        }
    )

    def score(self, *, query: str, intent: str, selected_modalities: list[str]) -> float:
        if not selected_modalities:
            return 0.2

        matched = sum(1 for item in selected_modalities if item in self.preferred_modalities)
        modality_score = matched / len(selected_modalities)

        intent_bias = 0.2 if intent in {"traffic_diagnosis", "policy_lookup", "trend_analysis"} else 0.0
        query_bias = 0.1 if any(token in query for token in ("分析", "检索", "证据", "多模态")) else 0.0
        return min(1.0, 0.5 + 0.3 * modality_score + intent_bias + query_bias)

    def execute(
        self,
        *,
        query: str,
        selected_modalities: list[str],
        context: SkillContext,
    ) -> SkillExecutionResult:
        retriever = context.tool_registry.get(self.retriever_tool_name)
        analyzer = context.tool_registry.get(self.analyzer_tool_name)

        evidence = retriever.retrieve(
            query=query,
            modalities=selected_modalities,
            top_k=context.settings.top_k_retrieval,
        )

        analysis_results = []
        for item in evidence:
            request = AnalysisRequest(
                query=query,
                modality=item.modality,
                context={"evidence_doc_id": item.doc_id},
            )
            analysis_results.append(analyzer.analyze(request))

        return SkillExecutionResult(
            evidence=evidence,
            analysis_results=analysis_results,
            selected_tools=[self.retriever_tool_name, self.analyzer_tool_name],
            diagnostics={
                "skill_type": "built_in",
                "hint": "Replace retriever/analyzer with MCP-backed multimodal implementations.",
            },
        )
