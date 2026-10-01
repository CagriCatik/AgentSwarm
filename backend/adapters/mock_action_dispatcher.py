"""Action dispatcher adapter providing deterministic execution for AgentSwarm."""

from datetime import datetime, timezone
import uuid
from backend.domain.action import ActionRequest, ActionResult, ActionStatus, ActionType
from backend.ports.action_dispatcher import ActionDispatcher


class MockActionDispatcher(ActionDispatcher):
    """Reliable action dispatcher executing swarm operational commands."""

    def dispatch(self, request: ActionRequest) -> ActionResult:
        now_iso = datetime.now(timezone.utc).isoformat()
        execution_id = f"EXEC-{uuid.uuid4().hex[:8].upper()}"

        details: dict = {
            "execution_id": execution_id,
            "target": request.target,
            "requester": request.requester,
            "parameters": request.parameters,
        }

        if request.action_type == ActionType.SCALE_SERVICE:
            instances = request.parameters.get("instances", 6)
            details["previous_instances"] = 4
            details["new_instances"] = instances
            details["status"] = "PODS_PROVISIONED"
            summary = f"Successfully scaled '{request.target}' to {instances} instances."

        elif request.action_type == ActionType.CIRCUIT_BREAKER_TRIP:
            threshold = request.parameters.get("threshold_pct", 5.0)
            details["circuit_state"] = "OPEN"
            details["trip_threshold"] = threshold
            summary = f"Circuit breaker tripped for '{request.target}' to protect downstream dependencies."

        elif request.action_type == ActionType.FAILOVER_TRIGGER:
            standby = request.parameters.get("standby_target", "eu-west-standby")
            details["failover_destination"] = standby
            details["traffic_shifted_pct"] = 100
            summary = f"Initiated active-standby failover for '{request.target}' towards {standby}."

        elif request.action_type == ActionType.NOTIFY_STAKEHOLDERS:
            channel = request.parameters.get("channel", "incident-response-slack")
            details["channel"] = channel
            details["broadcast_status"] = "SENT"
            summary = f"Sent operational broadcast regarding '{request.target}' to {channel}."

        elif request.action_type == ActionType.RESTART_POD:
            details["restart_policy"] = "GRACEFUL_ROLLING"
            details["pods_restarted"] = 4
            summary = f"Graceful rolling restart executed for '{request.target}'."

        else:
            details["action_type"] = request.action_type
            summary = f"Generic operational action '{request.action_type}' dispatched for '{request.target}'."

        return ActionResult(
            action_id=request.action_id,
            action_type=request.action_type,
            status=ActionStatus.SUCCESS,
            output_details=details,
            timestamp=now_iso,
            summary=summary,
        )
