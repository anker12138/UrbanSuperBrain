from __future__ import annotations

from typing import Protocol

from ..models import AnalysisRequest, AnalysisResult, EvidenceItem


class MultimodalEvidenceRetriever(Protocol):
    """Placeholder contract for a production retriever backend (e.g. MCP, Milvus, PG)."""

    def retrieve(self, query: str, modalities: list[str], top_k: int) -> list[EvidenceItem]:
        ...


class MultimodalFineAnalyzer(Protocol):
    """Placeholder contract for fine-grained multimodal analyzers."""

    def analyze(self, request: AnalysisRequest) -> AnalysisResult:
        ...
