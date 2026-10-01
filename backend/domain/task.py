"""Domain models for Swarm Tasks."""

from enum import Enum
from typing import Any, Optional
from pydantic import BaseModel, Field


class TaskPriority(str, Enum):
    LOW = "LOW"
    NORMAL = "NORMAL"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class TaskStatus(str, Enum):
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


class SwarmTask(BaseModel):
    """Core domain model representing a task executed by the Agent Swarm."""

    task_id: str = Field(..., description="Unique task identifier, e.g. TSK-101")
    title: str = Field(..., description="Human-readable title of the task")
    category: str = Field(default="General", description="Task classification category")
    description: str = Field(..., description="Detailed description of the task requirements")
    priority: TaskPriority = Field(default=TaskPriority.NORMAL, description="Execution priority")
    status: TaskStatus = Field(default=TaskStatus.PENDING, description="Current task lifecycle status")
    target_service: Optional[str] = Field(default=None, description="Optional target system or service")
    metadata: dict[str, Any] = Field(default_factory=dict, description="Arbitrary task context metadata")


class TaskResult(BaseModel):
    """Outcome and synthesis of an executed swarm task."""

    task_id: str = Field(..., description="Referenced task identifier")
    status: TaskStatus = Field(..., description="Final execution status")
    summary: str = Field(..., description="Executive summary of the completed task")
    findings: list[str] = Field(default_factory=list, description="Key operational findings or observations")
    recommendations: list[str] = Field(default_factory=list, description="Recommended next steps or actions")
    execution_time_ms: float = Field(default=0.0, description="Total execution duration in milliseconds")
