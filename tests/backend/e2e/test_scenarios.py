"""End-to-End scenario verification for AgentSwarm."""

from unittest.mock import MagicMock
import pytest
from backend.agents.coordinator.orchestrator import CoordinatorOrchestrator
from backend.agents.coordinator.a2a_client import A2AClient


@pytest.fixture
def mock_a2a_client():
    client = MagicMock(spec=A2AClient)

    def side_effect(url, text):
        if "8101" in url:
            # Analyst agent response
            return {
                "analysis_id": "ANL-E2E-101",
                "status": "DEGRADED",
                "evaluated_services": 4,
                "anomalies": ["LATENCY_BREACH", "HIGH_CPU"],
                "findings": ["auth-service p99 is 480ms", "CPU at 91.4%"],
                "summary": "auth-service in degraded state breaching latency SLA.",
            }
        elif "8102" in url:
            # Knowledge agent response
            return {
                "query": text,
                "document_id": "incident_response_playbook",
                "title": "Service Incident Response & Triage",
                "category": "Incident Management",
                "recommended_actions": [
                    "Activate circuit breaker on upstream gateway",
                    "Scale out auth-service instances from 4 to 8",
                    "Publish incident broadcast to engineering team",
                ],
                "source": "swarm://knowledge/incident_response_playbook",
                "summary": "Standard incident response procedure applied.",
            }
        elif "8103" in url:
            # Executor agent response
            return {
                "action_id": "ACT-E2E-101",
                "action_type": "SCALE_SERVICE",
                "status": "SUCCESS",
                "target": "auth-service",
                "output_details": {"instances": 8, "status": "PODS_PROVISIONED"},
                "summary": "auth-service scaled out to 8 instances.",
            }
        elif "8104" in url:
            # Reviewer agent response
            return {
                "audit_id": "AUD-E2E-101",
                "subject": text,
                "passed": True,
                "risk_level": "LOW",
                "findings": [],
                "recommendations": ["Maintain active telemetry monitoring"],
                "summary": "Safety and RBAC audit passed cleanly.",
            }
        return {}

    client.send_message.side_effect = side_effect
    return client


def test_scenario_critical_incident_mitigation(mock_a2a_client):
    """Scenario 1: Critical incident triage and automated mitigation."""
    orchestrator = CoordinatorOrchestrator(a2a_client=mock_a2a_client)
    res = orchestrator.run("auth-service latency spike incident")

    assert len(res) > 50
    assert "auth-service" in res.lower()
    assert mock_a2a_client.send_message.call_count >= 3


def test_scenario_security_compliance(mock_a2a_client):
    """Scenario 2: Data governance and security compliance audit."""
    orchestrator = CoordinatorOrchestrator(a2a_client=mock_a2a_client)
    res = orchestrator.run("Audit data-pipeline for PII and compliance")

    assert len(res) > 50
    assert "data-pipeline" in res.lower() or "auth-service" in res.lower()
