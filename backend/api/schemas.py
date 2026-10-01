"""Pydantic schemas for FastAPI UI API adapter."""

from typing import Any, Optional, Literal
from pydantic import BaseModel, Field


RuntimeStatus = Literal["idle", "queued", "running", "success", "error", "skipped"]
ComponentKind = Literal["user", "coordinator", "agent", "mcp", "tool", "data", "output"]
Protocol = Literal["a2a", "mcp", "application", "repository", "user"]


class TopologyNode(BaseModel):
    id: str
    kind: ComponentKind
    label: str
    description: Optional[str] = None
    capabilities: Optional[list[str]] = None
    tools: Optional[list[str]] = None
    metadata: Optional[dict[str, Any]] = None


class TopologyEdge(BaseModel):
    id: str
    source: str
    target: str
    protocol: Protocol
    label: Optional[str] = None


class TopologyResponse(BaseModel):
    nodes: list[TopologyNode]
    edges: list[TopologyEdge]


class CreateRunRequest(BaseModel):
    message: str = Field(..., description="User query or shipment number (e.g. SHP-4711)")
    model: Optional[str] = Field(None, description="Optional override for active model")


class CreateRunResponse(BaseModel):
    run_id: str
    trace_id: str
    status: RuntimeStatus
    created_at: str


class RunStatusResponse(BaseModel):
    run_id: str
    trace_id: str
    status: RuntimeStatus
    message: str
    final_answer: Optional[str] = None
    error: Optional[str] = None
    duration_ms: Optional[float] = None
    events_count: int


class ExecutionEvent(BaseModel):
    trace_id: str
    run_id: str
    sequence: int
    event: str  # component_started, component_completed, protocol_call_started, protocol_call_completed, run_finished
    timestamp: str
    component_id: Optional[str] = None
    source: Optional[str] = None
    target: Optional[str] = None
    protocol: Optional[Protocol] = None
    operation: Optional[str] = None
    duration_ms: Optional[float] = None
    status: Optional[RuntimeStatus] = None
    data: Optional[dict[str, Any]] = None
    error: Optional[str] = None
