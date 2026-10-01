"""Contract tests for AgentSwarm FastAPI Cockpit API adapter."""

import pytest
from starlette.testclient import TestClient
from backend.api.app import create_api_app


@pytest.fixture
def client():
    app = create_api_app()
    return TestClient(app)


def test_health_endpoint(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["system"] == "AgentSwarm"
    assert "services" in data
    assert "active_model" in data


def test_topology_endpoint(client):
    response = client.get("/api/topology")
    assert response.status_code == 200
    data = response.json()
    assert "nodes" in data
    assert "edges" in data

    node_ids = {n["id"] for n in data["nodes"]}
    assert "coordinator" in node_ids
    assert "analyst-agent" in node_ids
    assert "knowledge-agent" in node_ids
    assert "executor-agent" in node_ids
    assert "reviewer-agent" in node_ids
    assert "custom-agent" in node_ids
    assert "swarm-mcp" in node_ids

    # Verify edge protocols
    protocols = {e["protocol"] for e in data["edges"]}
    assert "a2a" in protocols
    assert "mcp" in protocols


def test_run_creation_and_status(client):
    response = client.post("/api/runs", json={"message": "Investigate latency spike and execute mitigation"})
    assert response.status_code == 200
    data = response.json()
    assert "run_id" in data
    assert "trace_id" in data
    assert data["status"] == "running"

    run_id = data["run_id"]
    status_res = client.get(f"/api/runs/{run_id}")
    assert status_res.status_code == 200
    status_data = status_res.json()
    assert status_data["run_id"] == run_id
    assert status_data["message"] == "Investigate latency spike and execute mitigation"
