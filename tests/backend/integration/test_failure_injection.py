"""Failure injection tests simulating infrastructure and agent outages in AgentSwarm."""

from unittest.mock import MagicMock
import pytest
from backend.common.exceptions import (
    AgentUnavailable,
    AgentTimeout,
    InvalidAgentResponse,
    RepositoryUnavailable,
)
from backend.agents.coordinator.orchestrator import CoordinatorOrchestrator
from backend.agents.coordinator.a2a_client import A2AClient
from backend.adapters.json_telemetry_repository import JsonTelemetryRepository
from backend.application.knowledge_service import KnowledgeService


def test_analyst_agent_down():
    """Simulate Analyst Agent connection failure."""
    client = MagicMock(spec=A2AClient)
    client.send_message.side_effect = AgentUnavailable("Analyst Agent offline at http://127.0.0.1:8101")

    orchestrator = CoordinatorOrchestrator(a2a_client=client)
    with pytest.raises(AgentUnavailable) as exc:
        orchestrator.run("Diagnose system metrics")
    assert "offline" in str(exc.value)


def test_a2a_timeout_simulation():
    """Simulate A2A timeout during specialist agent invocation."""
    client = MagicMock(spec=A2AClient)
    client.send_message.side_effect = AgentTimeout("A2A request timed out after 30s")

    orchestrator = CoordinatorOrchestrator(a2a_client=client)
    with pytest.raises(AgentTimeout) as exc:
        orchestrator.run("Diagnose system metrics")
    assert "timed out" in str(exc.value)


def test_invalid_agent_response_handling():
    """Simulate agent returning corrupt payload."""
    client = MagicMock(spec=A2AClient)
    client.send_message.side_effect = InvalidAgentResponse("JSON-RPC parse error from agent")

    orchestrator = CoordinatorOrchestrator(a2a_client=client)
    with pytest.raises(InvalidAgentResponse):
        orchestrator.run("Diagnose system metrics")


def test_corrupt_json_telemetry_file_handling(tmp_path):
    """Simulate malformed system_metrics.json file."""
    corrupt_file = tmp_path / "corrupt_metrics.json"
    corrupt_file.write_text("{corrupt: json content", encoding="utf-8")

    repo = JsonTelemetryRepository(metrics_file=corrupt_file)
    with pytest.raises(RepositoryUnavailable):
        repo.get_metrics()


def test_empty_knowledge_search_handling():
    """Simulate query yielding no playbook results."""
    mock_repo = MagicMock()
    mock_repo.search.return_value = MagicMock(results=[])

    service = KnowledgeService(mock_repo)
    res = service.search_knowledge("NONEXISTENT_TOPIC_123")
    assert res.results == []
