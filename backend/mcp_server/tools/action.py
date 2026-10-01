"""FastMCP tool implementations for operational action execution."""

from typing import Any
from backend.domain.action import ActionType
from backend.mcp_server.dependencies import get_container


def handle_execute_swarm_action(
    action_type: str,
    target: str,
    parameters: dict[str, Any] | None = None,
    requester: str = "AgentSwarm",
) -> dict[str, Any]:
    """Execute operational action via ActionDispatcher."""
    container = get_container()
    try:
        act_enum = ActionType(action_type.upper())
    except ValueError:
        act_enum = ActionType.GENERIC_DISPATCH

    res = container.action_service.execute_action(
        action_type=act_enum,
        target=target,
        parameters=parameters or {},
        requester=requester,
    )
    return res.model_dump()
