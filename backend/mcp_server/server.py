"""FastMCP Server implementation for AgentSwarm."""

from typing import Any
from mcp.server.fastmcp import FastMCP
from backend.common.config import get_config
from backend.mcp_server.tools.knowledge import (
    handle_search_knowledge_base,
    handle_get_knowledge_document,
)
from backend.mcp_server.tools.telemetry import (
    handle_get_system_metrics,
    handle_analyze_system_telemetry,
)
from backend.mcp_server.tools.action import handle_execute_swarm_action
from backend.mcp_server.tools.audit import handle_audit_compliance
from backend.mcp_server.tools.system import handle_get_swarm_health
from backend.mcp_server.resources.knowledge import handle_read_knowledge_resource


def create_mcp_server() -> FastMCP:
    """Instantiate and configure the AgentSwarm FastMCP server."""
    config = get_config()
    server = FastMCP(
        name="AgentSwarm-MCP-Server",
        host=config.mcp.host,
        port=config.mcp.port,
    )

    # Register tools
    @server.tool(name="search_knowledge_base", description="Search knowledge base guidelines, playbooks, and documentation.")
    def search_knowledge_base(query: str, limit: int = 5) -> dict[str, Any]:
        return handle_search_knowledge_base(query, limit)

    @server.tool(name="get_knowledge_document", description="Retrieve the full content of a specific knowledge document.")
    def get_knowledge_document(document_id: str) -> dict[str, Any]:
        return handle_get_knowledge_document(document_id)

    @server.tool(name="get_system_metrics", description="Retrieve operational telemetry metrics for services and clusters.")
    def get_system_metrics(cluster_id: str = "") -> dict[str, Any]:
        return handle_get_system_metrics(cluster_id)

    @server.tool(name="analyze_system_telemetry", description="Perform deterministic anomaly diagnosis on service telemetry.")
    def analyze_system_telemetry(cluster_id: str = "") -> dict[str, Any]:
        return handle_analyze_system_telemetry(cluster_id)

    @server.tool(name="execute_swarm_action", description="Execute an operational action across target services or infrastructure.")
    def execute_swarm_action(
        action_type: str,
        target: str,
        parameters: dict[str, Any] | None = None,
        requester: str = "AgentSwarm",
    ) -> dict[str, Any]:
        return handle_execute_swarm_action(action_type, target, parameters, requester)

    @server.tool(name="audit_compliance", description="Evaluate compliance, security, and risk assessment for a proposed action or subject.")
    def audit_compliance(subject: str, context: dict[str, Any] | None = None) -> dict[str, Any]:
        return handle_audit_compliance(subject, context)

    @server.tool(name="get_swarm_health", description="Retrieve health status and topology of the AgentSwarm.")
    def get_swarm_health() -> dict[str, Any]:
        return handle_get_swarm_health()

    # Register resource
    @server.resource("swarm://knowledge/{document_id}")
    def get_knowledge_resource(document_id: str) -> str:
        return handle_read_knowledge_resource(document_id)

    return server


mcp = create_mcp_server()


if __name__ == "__main__":
    config = get_config()
    print(f"Starting AgentSwarm FastMCP Server on {config.mcp.host}:{config.mcp.port}...")
    mcp.run(transport="sse")
