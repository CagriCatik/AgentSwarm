"""Live End-to-End integration test running real A2A servers, MCP, and live Ollama models."""

import uuid
import json
import pytest
from starlette.testclient import TestClient

from backend.agents.analyst.server import create_analyst_a2a_app
from backend.agents.knowledge.server import create_knowledge_a2a_app
from backend.agents.analyst.agent import AnalystAgent
from backend.agents.knowledge.agent import KnowledgeAgent
from backend.agents.coordinator.orchestrator import CoordinatorOrchestrator
from backend.agents.coordinator.a2a_client import A2AClient
from backend.agents.shared.model_factory import create_ollama_model


@pytest.fixture
def live_inproc_a2a_client():
    """Create an A2AClient routing requests to real in-process A2A Starlette apps."""
    cloud_model = create_ollama_model(model_id="gpt-oss:20b-cloud")
    analyst_agent = AnalystAgent(model=cloud_model)
    knowledge_agent = KnowledgeAgent(model=cloud_model)

    analyst_app = create_analyst_a2a_app(agent=analyst_agent)
    knowledge_app = create_knowledge_a2a_app(agent=knowledge_agent)

    analyst_client = TestClient(analyst_app)
    knowledge_client = TestClient(knowledge_app)

    client = A2AClient()

    def in_proc_send(url: str, text: str):
        payload = {
            "jsonrpc": "2.0",
            "method": "SendMessage",
            "params": {
                "message": {
                    "message_id": f"msg-{uuid.uuid4().hex[:8]}",
                    "role": "ROLE_USER",
                    "parts": [{"text": text}],
                }
            },
            "id": "1",
        }
        headers = {"A2A-Version": "1.0"}
        if "8101" in url:
            res = analyst_client.post("/", json=payload, headers=headers)
        else:
            res = knowledge_client.post("/", json=payload, headers=headers)

        body = res.json()
        result_part = body.get("result", {})
        msg = result_part.get("message") or result_part
        parts = msg.get("parts", [])
        if parts:
            raw_text = parts[0].get("text", "")
            try:
                return json.loads(raw_text)
            except Exception:
                return {"text": raw_text}
        return result_part

    client.send_message = in_proc_send
    return client


def test_live_full_e2e_pipeline_with_cloud_model(live_inproc_a2a_client):
    """Execute live E2E pipeline connecting real A2A servers, real MCP tools, and live cloud Ollama."""
    orchestrator = CoordinatorOrchestrator(
        a2a_client=live_inproc_a2a_client,
        model_name="gpt-oss:20b-cloud",
    )

    query = "Investigate auth-service latency spike and error rate"
    progress_steps = []

    def callback(step: str):
        progress_steps.append(step)

    response = orchestrator.run(query, callback=callback)

    # 1. Verify progress steps were reported
    assert len(progress_steps) >= 2
    assert any("Analyst" in s for s in progress_steps)

    # 2. Verify response contains core grounded operational facts
    res_lower = response.lower()
    assert "auth-service" in res_lower
    assert any(w in res_lower for w in ["latency", "analyst", "status", "telemetry", "service"])
