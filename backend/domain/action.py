"""Domain models for Swarm Action execution and dispatch."""

from enum import Enum
from typing import Any
from pydantic import BaseModel, Field


class ActionType(str, Enum):
    SCALE_SERVICE = "SCALE_SERVICE"
    CIRCUIT_BREAKER_TRIP = "CIRCUIT_BREAKER_TRIP"
    FAILOVER_TRIGGER = "FAILOVER_TRIGGER"
    NOTIFY_STAKEHOLDERS = "NOTIFY_STAKEHOLDERS"
    RESTART_POD = "RESTART_POD"
    GENERIC_DISPATCH = "GENERIC_DISPATCH"


class ActionStatus(str, Enum):
    PENDING = "PENDING"
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"


class ActionRequest(BaseModel):
    """Specification of an operational action to be executed."""

    action_id: str = Field(..., description="Unique action identifier")
    action_type: ActionType = Field(..., description="Type of action being dispatched")
    target: str = Field(..., description="Target system, service, or resource")
    parameters: dict[str, Any] = Field(default_factory=dict, description="Execution parameters")
    requester: str = Field(default="AgentSwarm", description="Agent or user requesting execution")


class ActionResult(BaseModel):
    """Outcome of an executed action."""

    action_id: str = Field(..., description="Referenced action ID")
    action_type: ActionType = Field(..., description="Type of action executed")
    status: ActionStatus = Field(default=ActionStatus.SUCCESS, description="Execution outcome status")
    output_details: dict[str, Any] = Field(default_factory=dict, description="Result payload or details")
    timestamp: str = Field(..., description="Execution completion timestamp")
    summary: str = Field(default="", description="Human-readable result summary")
