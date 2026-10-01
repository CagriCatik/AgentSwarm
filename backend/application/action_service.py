"""Application service for action execution and operational commands."""

import uuid
from typing import Any
from backend.domain.action import ActionRequest, ActionResult, ActionType
from backend.ports.action_dispatcher import ActionDispatcher


class ActionService:
    """Business logic for dispatching operational actions."""

    def __init__(self, dispatcher: ActionDispatcher):
        self.dispatcher = dispatcher

    def execute_action(
        self,
        action_type: ActionType,
        target: str,
        parameters: dict[str, Any] | None = None,
        requester: str = "AgentSwarm",
    ) -> ActionResult:
        action_id = f"ACT-{uuid.uuid4().hex[:8].upper()}"
        request = ActionRequest(
            action_id=action_id,
            action_type=action_type,
            target=target,
            parameters=parameters or {},
            requester=requester,
        )
        return self.dispatcher.dispatch(request)
