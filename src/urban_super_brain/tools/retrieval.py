from __future__ import annotations

from dataclasses import dataclass

from ..models import EvidenceItem, Provenance, UnifiedRecord
from .base import Retriever


@dataclass(slots=True)
class CoarseRetriever(Retriever):
    records: list[UnifiedRecord]

    def retrieve(self, query: str, modalities: list[str], top_k: int) -> list[EvidenceItem]:
        candidates = [record for record in self.records if record.modality in modalities]

        scored: list[tuple[float, UnifiedRecord]] = []
        tokens = {token for token in query.lower().split() if token.strip()}

        for record in candidates:
            text = f"{record.summary} {record.metadata}".lower()
            overlap = sum(1 for token in tokens if token in text)
            score = overlap / max(1, len(tokens))
            if score > 0:
                scored.append((score, record))

        scored.sort(key=lambda item: item[0], reverse=True)
        selected = scored[:top_k]

        return [
            EvidenceItem(
                doc_id=record.doc_id,
                modality=record.modality,
                summary=record.summary,
                score=score,
                metadata=record.metadata,
                provenance=Provenance.model_validate(record.provenance.model_dump()),
            )
            for score, record in selected
        ]


def build_demo_records() -> list[UnifiedRecord]:
    return [
        UnifiedRecord(
            doc_id="policy-001",
            source_id="gov-policy-2025-traffic",
            modality="policy_regulation",
            summary="城市高峰拥堵治理政策强调公交优先与信号配时优化。",
            embedding=[0.1, 0.2, 0.3],
            metadata={"city": "示例市", "year": 2025, "topic": "traffic"},
            provenance=Provenance(source_uri="oss://policy/traffic_2025.pdf", source_type="pdf"),
        ),
        UnifiedRecord(
            doc_id="traffic-110",
            source_id="iot-traffic-sensor-110",
            modality="traffic_flow",
            summary="主干道 A 在工作日 18:00-19:30 出现持续高流量低速态势。",
            embedding=[0.4, 0.2, 0.9],
            metadata={"road": "A", "timeslot": "18:00-19:30", "avg_speed": 21},
            provenance=Provenance(source_uri="oss://traffic/road_a_202603.csv", source_type="csv"),
            raw_data_uri="oss://traffic/raw/road_a_202603.parquet",
            raw_index_ref="traffic_idx:road_a",
        ),
        UnifiedRecord(
            doc_id="video-902",
            source_id="camera-grid-902",
            modality="video_surveillance",
            summary="路口 B 在晚高峰阶段出现排队长度增长与多次冲突点。",
            embedding=[0.9, 0.1, 0.6],
            metadata={"junction": "B", "timeslot": "17:30-19:00"},
            provenance=Provenance(source_uri="oss://video/junction_b_20260306.mp4", source_type="video"),
            raw_data_uri="oss://video/raw/junction_b_20260306.mp4",
            raw_index_ref="video_idx:junction_b",
        ),
    ]
