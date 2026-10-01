"""Integration tests for AgentSwarm specialist agents."""

from unittest.mock import MagicMock
from backend.agents.analyst.agent import AnalystAgent
from backend.agents.knowledge.agent import KnowledgeAgent
from backend.agents.executor.agent import ExecutorAgent
from backend.agents.reviewer.agent import ReviewerAgent
from backend.agents.shared.result_models import AnalystResult, KnowledgeResult, ExecutorResult, ReviewerResult


def test_analyst_agent_tool_isolation():
    """Verify Analyst Agent receives strictly analysis/telemetry tools."""
    dummy_model = MagicMock()
    agent = AnalystAgent(model=dummy_model)
    tool_names = [t.name for t in agent.tools]
    assert "get_system_metrics" in tool_names
    assert "analyze_system_telemetry" in tool_names
    assert "search_knowledge_base" not in tool_names
    assert "execute_swarm_action" not in tool_names


def test_knowledge_agent_tool_isolation():
    """Verify Knowledge Agent receives strictly knowledge tools."""
    dummy_model = MagicMock()
    agent = KnowledgeAgent(model=dummy_model)
    tool_names = [t.name for t in agent.tools]
    assert "search_knowledge_base" in tool_names
    assert "get_knowledge_document" in tool_names
    assert "get_system_metrics" not in tool_names
    assert "execute_swarm_action" not in tool_names


def test_executor_agent_tool_isolation():
    """Verify Executor Agent receives strictly action execution tools."""
    dummy_model = MagicMock()
    agent = ExecutorAgent(model=dummy_model)
    tool_names = [t.name for t in agent.tools]
    assert "execute_swarm_action" in tool_names
    assert "search_knowledge_base" not in tool_names


def test_reviewer_agent_tool_isolation():
    """Verify Reviewer Agent receives strictly audit compliance tools."""
    dummy_model = MagicMock()
    agent = ReviewerAgent(model=dummy_model)
    tool_names = [t.name for t in agent.tools]
    assert "audit_compliance" in tool_names
    assert "execute_swarm_action" not in tool_names


def test_analyst_agent_parse_result():
    dummy_model = MagicMock()
    agent = AnalystAgent(model=dummy_model)
    raw_json = """
    ```json
    {
      "analysis_id": "ANL-TEST",
      "status": "DEGRADED",
      "evaluated_services": 4,
      "anomalies": ["LATENCY_BREACH"],
      "findings": ["auth-service p99 is 480ms"],
      "summary": "auth-service degraded"
    }
    ```
    """
    res = agent._parse_result("test", raw_json)
    assert isinstance(res, AnalystResult)
    assert res.analysis_id == "ANL-TEST"
    assert res.status == "DEGRADED"
    assert "LATENCY_BREACH" in res.anomalies


def test_knowledge_agent_parse_result():
    dummy_model = MagicMock()
    agent = KnowledgeAgent(model=dummy_model)
    raw_json = """
    {
      "query": "outage",
      "document_id": "incident_response_playbook",
      "title": "Incident Response Playbook",
      "category": "Incident Management",
      "recommended_actions": ["Scale service", "Trip breaker"],
      "source": "swarm://knowledge/incident_response_playbook",
      "summary": "Playbook identified."
    }
    """
    res = agent._parse_result("outage", raw_json)
    assert isinstance(res, KnowledgeResult)
    assert res.document_id == "incident_response_playbook"
    assert len(res.recommended_actions) == 2
