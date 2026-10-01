"""Unit tests for AgentSwarm Application Layer services."""

import pytest
from backend.adapters.markdown_knowledge_repository import MarkdownKnowledgeRepository
from backend.adapters.json_telemetry_repository import JsonTelemetryRepository
from backend.adapters.mock_action_dispatcher import MockActionDispatcher
from backend.application.knowledge_service import KnowledgeService
from backend.application.telemetry_service import TelemetryService
from backend.application.action_service import ActionService
from backend.application.audit_service import AuditService
from backend.domain.action import ActionType, ActionStatus
from backend.domain.audit import RiskLevel


@pytest.fixture
def knowledge_service():
    repo = MarkdownKnowledgeRepository("data/knowledge")
    return KnowledgeService(repo)


@pytest.fixture
def telemetry_service():
    repo = JsonTelemetryRepository(
        metrics_file="data/telemetry/system_metrics.json",
        events_file="data/telemetry/service_events.json",
    )
    return TelemetryService(repo)


@pytest.fixture
def action_service():
    dispatcher = MockActionDispatcher()
    return ActionService(dispatcher)


@pytest.fixture
def audit_service():
    return AuditService()


def test_knowledge_service_search(knowledge_service):
    res = knowledge_service.search_knowledge("incident response playbook")
    assert res.total > 0
    assert res.results[0].document_id == "incident_response_playbook"


def test_knowledge_service_get_document(knowledge_service):
    doc = knowledge_service.get_document("data_governance_policy")
    assert doc is not None
    assert doc.document_id == "data_governance_policy"
    assert "Governance" in doc.category

    missing = knowledge_service.get_document("nonexistent")
    assert missing is None


def test_telemetry_service_analysis(telemetry_service):
    analysis = telemetry_service.analyze_system()
    assert analysis.total_services >= 4
    assert analysis.anomalies_detected >= 1
    assert "auth-service" in analysis.affected_services
    assert len(analysis.findings) >= 1


def test_action_service_execution(action_service):
    res = action_service.execute_action(
        action_type=ActionType.SCALE_SERVICE,
        target="auth-service",
        parameters={"instances": 6},
    )
    assert res.status == ActionStatus.SUCCESS
    assert res.output_details["new_instances"] == 6


def test_audit_service_compliance(audit_service):
    # Compliant scenario
    report_ok = audit_service.evaluate_compliance(
        subject="auth-service",
        context={"authorized": True, "contains_unmasked_pii": False, "signoff_approved": True},
    )
    assert report_ok.passed is True
    assert report_ok.overall_risk == RiskLevel.LOW

    # Non-compliant scenario (unmasked PII detected)
    report_pii = audit_service.evaluate_compliance(
        subject="data-pipeline",
        context={"authorized": True, "contains_unmasked_pii": True},
    )
    assert report_pii.passed is False
    assert report_pii.overall_risk == RiskLevel.CRITICAL
