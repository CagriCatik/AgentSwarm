"""Port interface for System Telemetry and Metrics Repository."""

from abc import ABC, abstractmethod
from typing import Optional
from backend.domain.telemetry import ServiceMetric, ServiceEvent


class TelemetryRepository(ABC):
    """Abstract port for accessing system metrics and infrastructure events."""

    @abstractmethod
    def get_metrics(self, cluster_id: Optional[str] = None) -> list[ServiceMetric]:
        """Fetch metrics for all services in a cluster."""
        pass

    @abstractmethod
    def get_service_metric(self, service_name: str) -> Optional[ServiceMetric]:
        """Fetch metrics for a specific named service."""
        pass

    @abstractmethod
    def get_events(self, service_name: Optional[str] = None, limit: int = 20) -> list[ServiceEvent]:
        """Fetch recent system events, optionally filtered by service."""
        pass
