from __future__ import annotations

from dataclasses import dataclass

from ..config import FINE_GRAINED_MODALITIES
from ..models import AnalysisRequest, AnalysisResult
from .base import Analyzer


@dataclass(slots=True)
class RawAnalysisTool(Analyzer):
    tool_name: str = "raw_analysis"

    def analyze(self, request: AnalysisRequest) -> AnalysisResult:
        if request.modality not in FINE_GRAINED_MODALITIES:
            return AnalysisResult(
                modality=request.modality,
                findings="当前模态未启用细粒度原始分析，建议仅使用证据检索结果。",
                confidence=0.55,
            )

        raw_hint = request.raw_data_uri or request.raw_index_ref or "N/A"
        return AnalysisResult(
            modality=request.modality,
            findings=f"已对模态 {request.modality} 执行细粒度分析，数据句柄: {raw_hint}",
            confidence=0.72,
            metrics={"path": "fine_grained", "tool": self.tool_name},
        )
