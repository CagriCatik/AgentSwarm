"""Contract tests for AgentSwarm A2A servers, Agent Cards, and JSON-RPC endpoints."""

import json
import pytest
from starlette.testclient import TestClient

from backend.agents.analyst.server import create_analyst_a2a_app
from backend.agents.knowledge.server import create_knowledge_a2a_app
from backend.agents.executor.server import create_executor_a2a_app
from backend.agents.reviewer.server import create_reviewer_a2a_app
from backend.agents.custom.server import create_custom_a2a_app


def test_analyst_a2a_contract():
    app = create_analyst_a2a_app()
    client = TestClient(app)

    # Health check
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["agent"] == "analyst"

    # Agent card query
    res = client.post("/", json={"jsonrpc": "2.0", "method": "get_agent_card", "id": "1"})
    assert res.status_code == 200
    card = res.json()["result"]
    assert card["name"] == "Analyst Agent"
    assert "analyze_system_telemetry" in card["skills"]

    # Execute inquiry
    res = client.post("/", json={"jsonrpc": "2.0", "method": "analyze", "params": {"query": "auth-service"}, "id": "2"})
    assert res.status_code == 200
    assert "result" in res.json()


def test_knowledge_a2a_contract():
    app = create_knowledge_a2a_app()
    client = TestClient(app)

    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["agent"] == "knowledge"

    res = client.post("/", json={"jsonrpc": "2.0", "method": "search", "params": {"query": "incident"}, "id": "1"})
    assert res.status_code == 200
    assert "result" in res.json()
    assert res.json()["result"]["document_id"] == "incident_response_playbook"


def test_executor_a2a_contract():
    app = create_executor_a2a_app()
    client = TestClient(app)

    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["agent"] == "executor"

    res = client.post("/", json={"jsonrpc": "2.0", "method": "execute", "params": {"task_input": "scale auth-service"}, "id": "1"})
    assert res.status_code == 200
    assert "result" in res.json()
    assert res.json()["result"]["status"] == "SUCCESS"


def test_reviewer_a2a_contract():
    app = create_reviewer_a2a_app()
    client = TestClient(app)

    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["agent"] == "reviewer"

    res = client.post("/", json={"jsonrpc": "2.0", "method": "audit", "params": {"subject": "auth-service"}, "id": "1"})
    assert res.status_code == 200
    assert "result" in res.json()
    assert res.json()["result"]["passed"] is True


def test_custom_a2a_contract():
    app = create_custom_a2a_app()
    client = TestClient(app)

    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["agent"] == "custom"

    res = client.post("/", json={"jsonrpc": "2.0", "method": "execute", "params": {"task_input": "custom benchmark"}, "id": "1"})
    assert res.status_code == 200
    assert "result" in res.json()
    assert res.json()["result"]["status"] == "SUCCESS"
