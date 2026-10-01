"""Structured output models for AgentSwarm specialist agents."""

from typing import Any
from pydantic import BaseModel, Field


class AnalystResult(BaseModel):
    """Structured result returned by the Analyst Agent."""

    analysis_id: str = Field(..., description="Unique analysis identifier")
    status: str = Field(default="SUCCESS", description="Operational status, e.g. SUCCESS or DEGRADED")
    evaluated_services: int = Field(default=0, description="Total count of services or resources evaluated")
    anomalies: list[str] = Field(default_factory=list, description="List of identified anomaly labels or services")
    findings: list[str] = Field(default_factory=list, description="Key operational findings or observations")
    summary: str = Field(..., description="Executive diagnosis summary")


class KnowledgeResult(BaseModel):
    """Structured result returned by the Knowledge Agent."""

    query: str = Field(..., description="Original search or knowledge inquiry")
    document_id: str = Field(..., description="Referenced governing document ID")
    title: str = Field(..., description="Title of the matched document")
    category: str = Field(default="General", description="Document category")
    recommended_actions: list[str] = Field(default_factory=list, description="Prescribed action steps from playbook")
    source: str = Field(..., description="Document reference or MCP resource URI")
    summary: str = Field(default="", description="Summary of guidance")


class ExecutorResult(BaseModel):
    """Structured result returned by the Executor Agent."""

    action_id: str = Field(..., description="Executed action identifier")
    action_type: str = Field(..., description="Type of action performed")
    status: str = Field(default="SUCCESS", description="Execution outcome status (e.g. SUCCESS, PENDING)")
    target: str = Field(..., description="Target service or entity")
    output_details: dict[str, Any] = Field(default_factory=dict, description="Execution result payload")
    summary: str = Field(..., description="Operational summary of executed action")


class ReviewerResult(BaseModel):
    """Structured result returned by the Reviewer Agent."""

    audit_id: str = Field(..., description="Unique audit reference")
    subject: str = Field(..., description="Evaluated action, service, or policy area")
    passed: bool = Field(default=True, description="Whether quality and policy checks passed")
    risk_level: str = Field(default="LOW", description="Assessed risk level: LOW, MEDIUM, HIGH, CRITICAL")
    findings: list[str] = Field(default_factory=list, description="Audit observations or policy violations")
    recommendations: list[str] = Field(default_factory=list, description="Sign-off conditions or next steps")
    summary: str = Field(..., description="Audit summary and sign-off decision")


class CustomResult(BaseModel):
    """Structured result returned by the Custom / Blueprint Agent."""

    status: str = Field(default="SUCCESS", description="Operation status (e.g. SUCCESS, PENDING, SKIPPED)")
    agent_name: str = Field(default="Custom Blueprint Agent", description="Name of the executing agent")
    task_input: str = Field(..., description="Echo or summary of the input task received")
    processed_data: dict[str, Any] = Field(default_factory=dict, description="Arbitrary custom domain data produced by the agent")
    recommendations: list[str] = Field(default_factory=list, description="Recommended operational action items")
    summary: str = Field(..., description="Clear operational summary of agent actions")
