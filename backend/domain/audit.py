"""Domain models for Quality Control, Policy Audit, and Compliance."""

from enum import Enum
from pydantic import BaseModel, Field


class RiskLevel(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class AuditCheck(BaseModel):
    """Single compliance check or policy verification item."""

    policy_id: str = Field(..., description="Unique policy identifier")
    policy_name: str = Field(..., description="Human-readable policy title")
    passed: bool = Field(..., description="True if verification succeeded")
    findings: list[str] = Field(default_factory=list, description="Observations or violations identified")
    risk_level: RiskLevel = Field(default=RiskLevel.LOW, description="Assessed risk level")


class AuditReport(BaseModel):
    """Overall audit synthesis produced by the Reviewer Agent."""

    audit_id: str = Field(..., description="Unique audit run reference")
    subject: str = Field(..., description="Evaluated action, service, or policy area")
    passed: bool = Field(..., description="True if all critical checks passed")
    checks: list[AuditCheck] = Field(default_factory=list, description="Detailed check items")
    overall_risk: RiskLevel = Field(default=RiskLevel.LOW, description="Aggregated risk tier")
    summary: str = Field(..., description="Audit summary and sign-off recommendation")
