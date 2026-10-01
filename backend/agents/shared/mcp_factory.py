"""MCP Tool factory converting FastMCP capabilities into smolagents Tools."""

import asyncio
import json
from typing import Any, Optional
from smolagents import Tool, tool
from mcp.server.fastmcp import FastMCP
from backend.mcp_server.server import create_mcp_server


def _run_async(coro):
    """Safely run async coroutine from synchronous context."""
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        loop = None

    if loop and loop.is_running():
        import concurrent.futures
        with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
            return pool.submit(asyncio.run, coro).result()
    else:
        return asyncio.run(coro)


class McpToolFactory:
    """Factory to create smolagents Tools wired to an MCP server instance."""

    def __init__(self, mcp_server: Optional[FastMCP] = None):
        self.server = mcp_server or create_mcp_server()

    def create_analyst_tools(self) -> list[Tool]:
        server = self.server

        @tool
        def get_system_metrics(cluster_id: str = "") -> str:
            """Retrieve operational telemetry metrics for services and clusters.

            Args:
                cluster_id: Optional cluster ID or leave blank for all clusters.
            """
            coro = server.call_tool("get_system_metrics", {"cluster_id": cluster_id})
            _, structured = _run_async(coro)
            return json.dumps(structured, indent=2)

        @tool
        def analyze_system_telemetry(cluster_id: str = "") -> str:
            """Perform deterministic anomaly diagnosis on service telemetry.

            Args:
                cluster_id: Optional cluster ID or leave blank for all clusters.
            """
            coro = server.call_tool("analyze_system_telemetry", {"cluster_id": cluster_id})
            _, structured = _run_async(coro)
            return json.dumps(structured, indent=2)

        return [get_system_metrics, analyze_system_telemetry]

    def create_knowledge_tools(self) -> list[Tool]:
        server = self.server

        @tool
        def search_knowledge_base(query: str, limit: int = 5) -> str:
            """Search knowledge base guidelines, playbooks, and documentation.

            Args:
                query: Search keywords or topic.
                limit: Maximum results to return (default: 5).
            """
            coro = server.call_tool("search_knowledge_base", {"query": query, "limit": limit})
            _, structured = _run_async(coro)
            return json.dumps(structured, indent=2)

        @tool
        def get_knowledge_document(document_id: str) -> str:
            """Retrieve the full content of a specific knowledge document.

            Args:
                document_id: Unique document ID, e.g. 'incident_response_playbook'.
            """
            coro = server.call_tool("get_knowledge_document", {"document_id": document_id})
            _, structured = _run_async(coro)
            return json.dumps(structured, indent=2)

        return [search_knowledge_base, get_knowledge_document]

    def create_executor_tools(self) -> list[Tool]:
        server = self.server

        @tool
        def execute_swarm_action(
            action_type: str,
            target: str,
            parameters: dict[str, Any] | None = None,
            requester: str = "ExecutorAgent",
        ) -> str:
            """Execute an operational action across target services or infrastructure.

            Args:
                action_type: Type of action: SCALE_SERVICE, CIRCUIT_BREAKER_TRIP, FAILOVER_TRIGGER, NOTIFY_STAKEHOLDERS, RESTART_POD.
                target: Target service or entity name.
                parameters: Execution parameters dictionary (optional).
                requester: Name of requesting entity.
            """
            coro = server.call_tool(
                "execute_swarm_action",
                {
                    "action_type": action_type,
                    "target": target,
                    "parameters": parameters or {},
                    "requester": requester,
                },
            )
            _, structured = _run_async(coro)
            return json.dumps(structured, indent=2)

        return [execute_swarm_action]

    def create_reviewer_tools(self) -> list[Tool]:
        server = self.server

        @tool
        def audit_compliance(subject: str, context: dict[str, Any] | None = None) -> str:
            """Evaluate compliance, security, and risk assessment for an action or subject.

            Args:
                subject: Target service, action, or subject being audited.
                context: Dictionary of contextual properties for policy verification.
            """
            coro = server.call_tool("audit_compliance", {"subject": subject, "context": context or {}})
            _, structured = _run_async(coro)
            return json.dumps(structured, indent=2)

        return [audit_compliance]


def get_analyst_mcp_tools(mcp_server: Optional[FastMCP] = None) -> list[Tool]:
    """Retrieve smolagents tools for Analyst Agent."""
    return McpToolFactory(mcp_server).create_analyst_tools()


def get_knowledge_mcp_tools(mcp_server: Optional[FastMCP] = None) -> list[Tool]:
    """Retrieve smolagents tools for Knowledge Agent."""
    return McpToolFactory(mcp_server).create_knowledge_tools()


def get_executor_mcp_tools(mcp_server: Optional[FastMCP] = None) -> list[Tool]:
    """Retrieve smolagents tools for Executor Agent."""
    return McpToolFactory(mcp_server).create_executor_tools()


def get_reviewer_mcp_tools(mcp_server: Optional[FastMCP] = None) -> list[Tool]:
    """Retrieve smolagents tools for Reviewer Agent."""
    return McpToolFactory(mcp_server).create_reviewer_tools()
