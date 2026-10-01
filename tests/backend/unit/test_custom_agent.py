"""Unit tests for Custom Blueprint Agent and Swarm specialist agent A2A integration."""

import json
from starlette.testclient import TestClient

from backend.common.config import get_config
from backend.agents.custom.agent import CustomAgent
from backend.agents.custom.server import create_custom_a2a_app
from backend.agents.analyst.agent import AnalystAgent
from backend.agents.analyst.server import create_analyst_a2a_app
from backend.agents.executor.agent import ExecutorAgent
from backend.agents.executor.server import create_executor_a2a_app
from backend.agents.reviewer.agent import ReviewerAgent
from backend.agents.reviewer.server import create_reviewer_a2a_app
from backend.agents.shared.result_models import CustomResult, AnalystResult, ExecutorResult, ReviewerResult
from backend.cli.chat import create_cli_coordinator


def test_custom_agent_initialization():
    cfg = get_config(force_reload=True)
    agent = CustomAgent()
    assert agent.system_prompt == cfg.prompts.custom_agent
    assert "Custom Blueprint Agent" in agent.system_prompt


def test_custom_agent_process_task():
    agent = CustomAgent()
    result = agent.process_task("Evaluate custom domain benchmark parameter")
    assert isinstance(result, CustomResult)
    assert result.status == "SUCCESS"
    assert result.agent_name == "Custom Blueprint Agent"
    assert "Evaluate custom domain benchmark" in result.task_input


def test_custom_agent_a2a_server_endpoint():
    app = create_custom_a2a_app()
    client = TestClient(app)

    # 1. Health check
    h = client.get("/health")
    assert h.status_code == 200
    assert h.json()["status"] == "HEALTHY"

    # 2. JSON-RPC call
    payload = {
        "jsonrpc": "2.0",
        "method": "execute",
        "params": {"task_input": "Run blueprint verification"},
        "id": "1",
    }
    res = client.post("/", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert "result" in data
    assert data["result"]["status"] == "SUCCESS"


def test_analyst_agent_execution_and_a2a():
    agent = AnalystAgent()
    result = agent.process_task("Diagnose auth-service latency")
    assert isinstance(result, AnalystResult)
    assert result.evaluated_services >= 1

    app = create_analyst_a2a_app(agent=agent)
    client = TestClient(app)
    res = client.post("/", json={"jsonrpc": "2.0", "method": "execute", "params": {"task_input": "test"}, "id": "1"})
    assert res.status_code == 200
    assert "result" in res.json()


def test_executor_agent_execution_and_a2a():
    agent = ExecutorAgent()
    result = agent.process_task("Scale auth-service instances to 6")
    assert isinstance(result, ExecutorResult)
    assert result.status == "SUCCESS"

    app = create_executor_a2a_app(agent=agent)
    client = TestClient(app)
    res = client.post("/", json={"jsonrpc": "2.0", "method": "execute", "params": {"task_input": "scale"}, "id": "1"})
    assert res.status_code == 200
    assert "result" in res.json()


def test_reviewer_agent_execution_and_a2a():
    agent = ReviewerAgent()
    result = agent.process_task("Audit data-pipeline for compliance")
    assert isinstance(result, ReviewerResult)
    assert result.passed is True

    app = create_reviewer_a2a_app(agent=agent)
    client = TestClient(app)
    res = client.post("/", json={"jsonrpc": "2.0", "method": "execute", "params": {"task_input": "audit"}, "id": "1"})
    assert res.status_code == 200
    assert "result" in res.json()


def test_coordinator_swarm_orchestration():
    coordinator = create_cli_coordinator()
    orchestrator = coordinator.orchestrator

    assert orchestrator.registry.get("analyst") is not None
    assert orchestrator.registry.get("knowledge") is not None
    assert orchestrator.registry.get("executor") is not None
    assert orchestrator.registry.get("reviewer") is not None
    assert orchestrator.registry.get("custom") is not None

    answer = coordinator.handle_request("Investigate auth-service latency spike and apply remediation")
    assert len(answer) > 50
    assert "auth-service" in answer.lower()
