from __future__ import annotations

from dataclasses import dataclass, field


ALL_MODALITIES = (
    "policy_regulation",
    "code_snippet",
    "statistical_yearbook",
    "traffic_flow",
    "spatiotemporal_trajectory",
    "social_network",
    "network_traffic",
    "satellite_remote_sensing",
    "street_view_image",
    "video_surveillance",
)

FINE_GRAINED_MODALITIES = {
    "video_surveillance",
    "satellite_remote_sensing",
    "street_view_image",
    "traffic_flow",
    "network_traffic",
}


@dataclass(slots=True)
class CompliancePolicy:
    high_risk_action: str = "block"
    medium_risk_action: str = "mask"
    low_risk_action: str = "warn"


@dataclass(slots=True)
class AgentSettings:
    top_k_retrieval: int = 5
    max_subtasks: int = 5
    enable_reflection: bool = True
    compliance: CompliancePolicy = field(default_factory=CompliancePolicy)
