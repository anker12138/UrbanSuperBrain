from __future__ import annotations

from dataclasses import dataclass

from .config import CompliancePolicy
from .models import ComplianceDecision


@dataclass(slots=True)
class ComplianceGuard:
    policy: CompliancePolicy

    def review_text(self, text: str) -> ComplianceDecision:
        lowered = text.lower()
        reasons: list[str] = []

        if "身份证" in text or "phone" in lowered or "手机号" in text:
            reasons.append("检测到敏感个人信息")
            return ComplianceDecision(
                is_allowed=False,
                risk_level="high",
                action=self.policy.high_risk_action,
                reasons=reasons,
            )

        if "精确坐标" in text or "exact location" in lowered:
            reasons.append("检测到中风险位置敏感信息")
            masked = text.replace("精确坐标", "[已脱敏坐标]")
            return ComplianceDecision(
                is_allowed=True,
                risk_level="medium",
                action=self.policy.medium_risk_action,
                reasons=reasons,
                masked_text=masked,
            )

        return ComplianceDecision(
            is_allowed=True,
            risk_level="low",
            action=self.policy.low_risk_action,
            reasons=["未检测到违规特征"],
        )
