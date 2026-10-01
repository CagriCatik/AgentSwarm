"""Unit tests for AgentSwarm domain models."""

import pytest
from pydantic import ValidationError
from backend.domain.task import SwarmTask, TaskStatus, TaskPriority, TaskResult
from backend.domain.knowledge import KnowledgeDoc, KnowledgeSearchResult, KnowledgeSearchResponse
from backend.domain.telemetry import ServiceMetric, ServiceEvent, TelemetryAnalysis
from backend.domain.action import ActionRequest, ActionResult, ActionType, ActionStatus
from backend.domain.audit import AuditCheck, AuditReport, RiskLevel


def test_swarm_task_model_valid():
    task = SwarmTask(
        task_id="TSK-101",
        title="Service Outage Triage",
        description="Diagnose auth-service latency spike",
        priority=TaskPriority.HIGH,
        status=TaskStatus.RUNNING,
        target_service="auth-service",
    )
    assert task.task_id == "TSK-101"
    assert task.priority == TaskPriority.HIGH
    assert task.status == TaskStatus.RUNNING
    assert task.target_service == "auth-service"


def test_swarm_task_invalid_status():
    with pytest.raises(ValidationError):
        SwarmTask(
            task_id="TSK-101",
            title="Service Outage Triage",
            description="Invalid status test",
            status="UNKNOWN_STATUS",  # type: ignore
        )


def test_knowledge_models():
    doc = KnowledgeDoc(
        document_id="incident_playbook",
        title="Incident Playbook",
        category="Incident Management",
        content="# Incident Playbook",
        tags=["incident", "outage"],
    )
    assert doc.document_id == "incident_playbook"
    assert doc.tags == ["incident", "outage"]

    result = KnowledgeSearchResult(
        document_id=doc.document_id,
        title=doc.title,
        score=0.92,
        excerpt="Diagnose latency spikes",
        tags=doc.tags,
    )
    response = KnowledgeSearchResponse(results=[result], total=1)
    assert len(response.results) == 1
    assert response.results[0].score == 0.92


def test_telemetry_models():
    metric = ServiceMetric(
        service_name="auth-service",
        status="DEGRADED",
        cpu_usage_pct=91.4,
        p99_latency_ms=480,
        error_rate_pct=4.85,
        anomaly_detected=True,
    )
    assert metric.anomaly_detected is True
    assert metric.p99_latency_ms == 480

    event = ServiceEvent(
        event_id="EVT-001",
        service="auth-service",
        timestamp="2026-10-01T12:00:00Z",
        severity="CRITICAL",
        event_type="LATENCY_BREACH",
        message="p99 crossed SLA threshold",
    )
    assert event.severity == "CRITICAL"

    analysis = TelemetryAnalysis(
        total_services=4,
        anomalies_detected=1,
        affected_services=["auth-service"],
        findings=["auth-service latency breach"],
        summary="1 anomaly detected",
    )
    assert analysis.anomalies_detected == 1


def test_action_and_audit_models():
    req = ActionRequest(
        action_id="ACT-001",
        action_type=ActionType.SCALE_SERVICE,
        target="auth-service",
        parameters={"instances": 6},
    )
    res = ActionResult(
        action_id=req.action_id,
        action_type=req.action_type,
        status=ActionStatus.SUCCESS,
        output_details={"new_instances": 6},
        timestamp="2026-10-01T12:00:00Z",
        summary="Service scaled",
    )
    assert res.status == ActionStatus.SUCCESS
    assert res.output_details["new_instances"] == 6

    check = AuditCheck(
        policy_id="POL-01",
        policy_name="RBAC",
        passed=True,
        risk_level=RiskLevel.LOW,
    )
    report = AuditReport(
        audit_id="AUD-001",
        subject="auth-service",
        passed=True,
        checks=[check],
        overall_risk=RiskLevel.LOW,
        summary="All checks passed",
    )
    assert report.passed is True
    assert report.overall_risk == RiskLevel.LOW
