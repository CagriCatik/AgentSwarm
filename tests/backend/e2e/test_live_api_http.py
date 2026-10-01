"""Live HTTP tests for the documented AgentSwarm FastAPI backend API."""

import os
import subprocess
import sys
import time

import httpx
import pytest


LIVE_API_HOST = "127.0.0.1"
LIVE_API_PORT = "8016"
LIVE_API_BASE_URL = f"http://{LIVE_API_HOST}:{LIVE_API_PORT}"


@pytest.fixture(scope="module")
def live_api_server():
    env = os.environ.copy()
    env.update(
        {
            "COCKPIT_HOST": LIVE_API_HOST,
            "COCKPIT_PORT": LIVE_API_PORT,
            "PYTHONUNBUFFERED": "1",
        }
    )

    process = subprocess.Popen(
        [sys.executable, "main.py", "--mode", "cockpit"],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        env=env,
    )

    try:
        with httpx.Client(timeout=2.0) as client:
            deadline = time.time() + 30
            while time.time() < deadline:
                if process.poll() is not None:
                    output = process.stdout.read() if process.stdout else ""
                    raise RuntimeError(f"Live API server exited early:\n{output}")
                try:
                    response = client.get(f"{LIVE_API_BASE_URL}/api/health")
                    if response.status_code == 200:
                        break
                except httpx.RequestError:
                    time.sleep(0.5)
            else:
                raise TimeoutError("Timed out waiting for live API server")

        yield LIVE_API_BASE_URL
    finally:
        process.terminate()
        try:
            process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=5)


def test_live_docs_and_openapi_schema(live_api_server):
    with httpx.Client(base_url=live_api_server, timeout=10.0) as client:
        docs_response = client.get("/docs")
        assert docs_response.status_code == 200
        assert "swagger" in docs_response.text.lower()

        schema_response = client.get("/openapi.json")
        assert schema_response.status_code == 200
        schema = schema_response.json()

    assert schema["info"]["title"] == "AgentSwarm Multi-Agent Cockpit API"
    for path in (
        "/api/health",
        "/api/topology",
        "/api/runs",
        "/api/runs/{run_id}",
        "/api/runs/{run_id}/events",
    ):
        assert path in schema["paths"]


def test_live_health_and_topology_endpoints(live_api_server):
    with httpx.Client(base_url=live_api_server, timeout=10.0) as client:
        health_response = client.get("/api/health")
        topology_response = client.get("/api/topology")

    assert health_response.status_code == 200
    health = health_response.json()
    assert health["status"] == "ok"
    assert health["system"] == "AgentSwarm"
    assert "active_model" in health
    assert "services" in health

    assert topology_response.status_code == 200
    topology = topology_response.json()
    node_ids = {node["id"] for node in topology["nodes"]}
    edge_protocols = {edge["protocol"] for edge in topology["edges"]}
    assert {"coordinator", "analyst-agent", "knowledge-agent", "executor-agent", "reviewer-agent", "swarm-mcp"}.issubset(node_ids)
    assert {"a2a", "mcp"}.issubset(edge_protocols)


def test_live_run_lifecycle_endpoint_creates_real_run(live_api_server):
    with httpx.Client(base_url=live_api_server, timeout=15.0) as client:
        create_response = client.post("/api/runs", json={"message": "Diagnose telemetry and execute mitigation"})
        assert create_response.status_code == 200
        created = create_response.json()

        run_id = created["run_id"]
        status_response = client.get(f"/api/runs/{run_id}")
        missing_response = client.get("/api/runs/not-a-real-run")

    assert created["status"] == "running"
    assert created["trace_id"]

    assert status_response.status_code == 200
    status = status_response.json()
    assert status["run_id"] == run_id
    assert status["message"] == "Diagnose telemetry and execute mitigation"
    assert status["status"] in {"running", "success", "error"}

    assert missing_response.status_code == 404
