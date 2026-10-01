"""Contract tests for AgentSwarm FastMCP Server."""

import pytest
from backend.mcp_server.server import create_mcp_server


@pytest.fixture
def mcp_server():
    return create_mcp_server()


@pytest.mark.asyncio
async def test_mcp_discovery_and_tool_listing(mcp_server):
    tools = await mcp_server.list_tools()
    tool_names = [t.name for t in tools]
    assert "search_knowledge_base" in tool_names
    assert "get_knowledge_document" in tool_names
    assert "get_system_metrics" in tool_names
    assert "analyze_system_telemetry" in tool_names
    assert "execute_swarm_action" in tool_names
    assert "audit_compliance" in tool_names
    assert "get_swarm_health" in tool_names


@pytest.mark.asyncio
async def test_mcp_search_knowledge_contract(mcp_server):
    _, structured = await mcp_server.call_tool("search_knowledge_base", {"query": "incident response", "limit": 2})
    assert structured["query"] == "incident response"
    results = structured["results"]
    assert len(results) > 0
    assert results[0]["document_id"] == "incident_response_playbook"


@pytest.mark.asyncio
async def test_mcp_get_system_metrics_contract(mcp_server):
    _, structured = await mcp_server.call_tool("get_system_metrics", {"cluster_id": ""})
    assert structured["service_count"] >= 4
    service_names = [m["service_name"] for m in structured["metrics"]]
    assert "auth-service" in service_names


@pytest.mark.asyncio
async def test_mcp_analyze_telemetry_contract(mcp_server):
    _, structured = await mcp_server.call_tool("analyze_system_telemetry", {"cluster_id": ""})
    assert structured["total_services"] >= 4
    assert "auth-service" in structured["affected_services"]


@pytest.mark.asyncio
async def test_mcp_execute_action_contract(mcp_server):
    _, structured = await mcp_server.call_tool(
        "execute_swarm_action",
        {
            "action_type": "SCALE_SERVICE",
            "target": "auth-service",
            "parameters": {"instances": 8},
        },
    )
    assert structured["status"] == "SUCCESS"
    assert structured["output_details"]["new_instances"] == 8


@pytest.mark.asyncio
async def test_mcp_audit_compliance_contract(mcp_server):
    _, structured = await mcp_server.call_tool(
        "audit_compliance",
        {"subject": "auth-service", "context": {"authorized": True}},
    )
    assert structured["passed"] is True
    assert structured["overall_risk"] == "LOW"


@pytest.mark.asyncio
async def test_mcp_read_knowledge_resource(mcp_server):
    contents = await mcp_server.read_resource("swarm://knowledge/incident_response_playbook")
    assert len(contents) > 0
    assert "Incident Response" in contents[0].content


@pytest.mark.asyncio
async def test_mcp_read_knowledge_resource_unknown(mcp_server):
    contents = await mcp_server.read_resource("swarm://knowledge/unknown_guideline")
    assert "Error:" in contents[0].content
