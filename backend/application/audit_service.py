"""Application service for compliance, safety, and policy audits."""

import uuid
from typing import Any
from backend.domain.audit import AuditCheck, AuditReport, RiskLevel


class AuditService:
    """Business logic for evaluating compliance and auditing actions."""

    def evaluate_compliance(self, subject: str, context: dict[str, Any] | None = None) -> AuditReport:
        ctx = context or {}
        audit_id = f"AUD-{uuid.uuid4().hex[:8].upper()}"
        checks: list[AuditCheck] = []

        # Check 1: Authorization & RBAC
        has_auth = ctx.get("authorized", True)
        checks.append(AuditCheck(
            policy_id="POL-RBAC-01",
            policy_name="Role-Based Access Control Verification",
            passed=bool(has_auth),
            findings=[] if has_auth else ["Missing required authorization credentials."],
            risk_level=RiskLevel.LOW if has_auth else RiskLevel.HIGH,
        ))

        # Check 2: PII & Data Privacy
        contains_pii = ctx.get("contains_unmasked_pii", False)
        checks.append(AuditCheck(
            policy_id="POL-DATA-02",
            policy_name="Data Governance & PII Masking Verification",
            passed=not bool(contains_pii),
            findings=["Unmasked PII detected in context payload."] if contains_pii else [],
            risk_level=RiskLevel.CRITICAL if contains_pii else RiskLevel.LOW,
        ))

        # Check 3: Safety Guardrails
        destructive = ctx.get("destructive_operation", False)
        requires_signoff = ctx.get("signoff_approved", True)
        safety_passed = not destructive or requires_signoff
        checks.append(AuditCheck(
            policy_id="POL-SAFE-03",
            policy_name="Operational Safety & Blast Radius Guardrails",
            passed=safety_passed,
            findings=["Destructive operation requires explicit operator sign-off."] if not safety_passed else [],
            risk_level=RiskLevel.MEDIUM if not safety_passed else RiskLevel.LOW,
        ))

        all_passed = all(c.passed for c in checks)
        highest_risk = RiskLevel.LOW
        for c in checks:
            if c.risk_level == RiskLevel.CRITICAL:
                highest_risk = RiskLevel.CRITICAL
                break
            elif c.risk_level == RiskLevel.HIGH and highest_risk != RiskLevel.CRITICAL:
                highest_risk = RiskLevel.HIGH
            elif c.risk_level == RiskLevel.MEDIUM and highest_risk == RiskLevel.LOW:
                highest_risk = RiskLevel.MEDIUM

        summary = (
            f"Audit for '{subject}' completed: {'APPROVED' if all_passed else 'NON-COMPLIANT'}. "
            f"Evaluated {len(checks)} policies, overall risk level is {highest_risk.value}."
        )

        return AuditReport(
            audit_id=audit_id,
            subject=subject,
            passed=all_passed,
            checks=checks,
            overall_risk=highest_risk,
            summary=summary,
        )
