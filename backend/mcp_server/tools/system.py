"""FastMCP system health and discovery tool."""

from typing import Any
from backend.common.config import get_config


def handle_get_swarm_health() -> dict[str, Any]:
    """Retrieve health and configuration topology of the AgentSwarm."""
    config = get_config()
    return {
        "status": "HEALTHY",
        "system": "AgentSwarm",
        "mcp_server": {
            "host": config.mcp.host,
            "port": config.mcp.port,
        },
        "agents": {
            "analyst": {"port": config.agents.analyst.port, "protocol": "Google A2A"},
            "knowledge": {"port": config.agents.knowledge.port, "protocol": "Google A2A"},
            "executor": {"port": config.agents.executor.port, "protocol": "Google A2A"},
            "reviewer": {"port": config.agents.reviewer.port, "protocol": "Google A2A"},
            "custom": {"port": config.agents.custom.port, "protocol": "Google A2A"},
        },
    }
