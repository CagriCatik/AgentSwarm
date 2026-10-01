"""Domain models for telemetry and system performance metrics."""

from typing import Optional
from pydantic import BaseModel, Field


class ServiceMetric(BaseModel):
    """Operational metric snapshot for a service instance."""

    service_name: str = Field(..., description="Service name identifier")
    status: str = Field(default="HEALTHY", description="Current health status (HEALTHY, DEGRADED, DOWN)")
    cpu_usage_pct: float = Field(default=0.0, description="CPU usage percentage")
    memory_usage_pct: float = Field(default=0.0, description="Memory consumption percentage")
    p99_latency_ms: int = Field(default=0, description="99th percentile response latency in milliseconds")
    error_rate_pct: float = Field(default=0.0, description="Error rate percentage")
    active_instances: int = Field(default=1, description="Number of healthy instances running")
    alert: Optional[str] = Field(default=None, description="Active alert label if abnormal")
    anomaly_detected: bool = Field(default=False, description="Flag indicating anomaly threshold breach")


class ServiceEvent(BaseModel):
    """Telemetry log or infrastructure event."""

    event_id: str = Field(..., description="Unique event identifier")
    service: str = Field(..., description="Associated service name")
    timestamp: str = Field(..., description="ISO-8601 timestamp string")
    severity: str = Field(..., description="Severity level: INFO, WARNING, CRITICAL")
    event_type: str = Field(..., description="Classification category of the event")
    message: str = Field(..., description="Detailed event description")


class TelemetryAnalysis(BaseModel):
    """Aggregated analysis report produced by the Analyst Specialist Agent."""

    total_services: int = Field(default=0, description="Count of evaluated services")
    anomalies_detected: int = Field(default=0, description="Count of services breaching health thresholds")
    affected_services: list[str] = Field(default_factory=list, description="Names of services with active alerts")
    findings: list[str] = Field(default_factory=list, description="Observations derived from metrics")
    summary: str = Field(..., description="Executive summary of the telemetry status")
