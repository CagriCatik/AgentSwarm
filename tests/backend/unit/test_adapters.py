"""Unit tests for AgentSwarm repository and execution adapters."""

from pathlib import Path
import pytest
from backend.adapters.markdown_knowledge_repository import MarkdownKnowledgeRepository
from backend.adapters.json_telemetry_repository import JsonTelemetryRepository
from backend.adapters.json_task_repository import JsonTaskRepository
from backend.adapters.mock_action_dispatcher import MockActionDispatcher
from backend.domain.action import ActionRequest, ActionType, ActionStatus
from backend.common.exceptions import RepositoryUnavailable


def test_knowledge_repository_load_and_search():
    repo = MarkdownKnowledgeRepository("data/knowledge")
    docs = repo.list_all()
    assert len(docs) >= 3

    incident_doc = repo.get_by_id("incident_response_playbook")
    assert incident_doc is not None
    assert "Incident" in incident_doc.title
    assert "remediation" in incident_doc.tags

    search_res = repo.search("latency incident outage")
    assert search_res.total > 0
    assert search_res.results[0].document_id == "incident_response_playbook"


def test_knowledge_repository_missing_dir():
    repo = MarkdownKnowledgeRepository("data/nonexistent_dir")
    with pytest.raises(RepositoryUnavailable):
        repo.list_all()


def test_telemetry_repository():
    repo = JsonTelemetryRepository(
        metrics_file="data/telemetry/system_metrics.json",
        events_file="data/telemetry/service_events.json",
    )
    metrics = repo.get_metrics()
    assert len(metrics) >= 4

    auth_metric = repo.get_service_metric("auth-service")
    assert auth_metric is not None
    assert auth_metric.status == "DEGRADED"
    assert auth_metric.anomaly_detected is True

    events = repo.get_events()
    assert len(events) >= 3
    auth_events = repo.get_events(service_name="auth-service")
    assert len(auth_events) >= 2


def test_task_repository():
    repo = JsonTaskRepository("data/tasks/sample_tasks.json")
    tasks = repo.list_tasks()
    assert len(tasks) >= 3

    t101 = repo.get_by_id("TSK-101")
    assert t101 is not None
    assert t101.target_service == "auth-service"


def test_action_dispatcher():
    dispatcher = MockActionDispatcher()
    req = ActionRequest(
        action_id="ACT-TEST-01",
        action_type=ActionType.SCALE_SERVICE,
        target="auth-service",
        parameters={"instances": 8},
    )
    res = dispatcher.dispatch(req)
    assert res.status == ActionStatus.SUCCESS
    assert res.output_details["new_instances"] == 8
    assert "scaled 'auth-service' to 8" in res.summary
