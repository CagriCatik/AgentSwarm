"""FastMCP tools for AgentSwarm."""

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

__all__ = [
    "handle_search_knowledge_base",
    "handle_get_knowledge_document",
    "handle_get_system_metrics",
    "handle_analyze_system_telemetry",
    "handle_execute_swarm_action",
    "handle_audit_compliance",
    "handle_get_swarm_health",
]
