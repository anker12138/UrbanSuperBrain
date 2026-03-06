from __future__ import annotations

from abc import ABC, abstractmethod

from ..models import AnalysisRequest, AnalysisResult, EvidenceItem


class Retriever(ABC):
    @abstractmethod
    def retrieve(
        self,
        query: str,
        modalities: list[str],
        top_k: int,
    ) -> list[EvidenceItem]:
        raise NotImplementedError


class Analyzer(ABC):
    @abstractmethod
    def analyze(self, request: AnalysisRequest) -> AnalysisResult:
        raise NotImplementedError
