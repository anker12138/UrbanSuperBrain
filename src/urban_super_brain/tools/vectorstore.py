from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable
import math

from ..models import UnifiedRecord


def _cosine(a: list[float], b: list[float]) -> float:
    if not a or not b:
        return 0.0
    denom_a = math.sqrt(sum(x * x for x in a))
    denom_b = math.sqrt(sum(x * x for x in b))
    if denom_a == 0 or denom_b == 0:
        return 0.0
    return sum(x * y for x, y in zip(a, b)) / (denom_a * denom_b)


@dataclass(slots=True)
class InMemoryVectorStore:
    records: list[UnifiedRecord]

    def upsert(self, records: Iterable[UnifiedRecord]) -> None:
        # simple append/replace by doc_id
        existing = {r.doc_id: r for r in self.records}
        for r in records:
            existing[r.doc_id] = r
        self.records = list(existing.values())

    def query(self, query_embedding: list[float], top_k: int = 5, modalities: list[str] | None = None) -> list[tuple[float, UnifiedRecord]]:
        candidates = [r for r in self.records if (modalities is None or r.modality in modalities)]
        scored: list[tuple[float, UnifiedRecord]] = []
        for r in candidates:
            if not getattr(r, "embedding", None):
                continue
            score = _cosine(query_embedding, r.embedding)
            scored.append((score, r))
        scored.sort(key=lambda t: t[0], reverse=True)
        return scored[:top_k]
