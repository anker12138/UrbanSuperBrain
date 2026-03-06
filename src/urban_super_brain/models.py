from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


RiskLevel = Literal["low", "medium", "high"]


class Provenance(BaseModel):
    source_uri: str
    source_type: str
    checksum: str | None = None
    captured_at: str | None = None


class UnifiedRecord(BaseModel):
    doc_id: str
    source_id: str
    modality: str
    summary: str
    embedding: list[float] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)
    provenance: Provenance
    raw_data_uri: str | None = None
    raw_index_ref: str | None = None


class EvidenceItem(BaseModel):
    doc_id: str
    modality: str
    summary: str
    score: float
    metadata: dict[str, Any] = Field(default_factory=dict)
    provenance: Provenance


class AnalysisRequest(BaseModel):
    query: str
    modality: str
    raw_data_uri: str | None = None
    raw_index_ref: str | None = None
    context: dict[str, Any] = Field(default_factory=dict)


class AnalysisResult(BaseModel):
    modality: str
    findings: str
    confidence: float = 0.5
    metrics: dict[str, Any] = Field(default_factory=dict)
    evidence_ids: list[str] = Field(default_factory=list)


class ComplianceDecision(BaseModel):
    is_allowed: bool
    risk_level: RiskLevel
    action: str
    reasons: list[str] = Field(default_factory=list)
    masked_text: str | None = None
