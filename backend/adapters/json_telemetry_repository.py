"""JSON file adapter for TelemetryRepository port."""

import json
from pathlib import Path
from typing import Optional
from backend.domain.telemetry import ServiceMetric, ServiceEvent
from backend.ports.telemetry_repository import TelemetryRepository
from backend.common.exceptions import RepositoryUnavailable


class JsonTelemetryRepository(TelemetryRepository):
    """File-backed telemetry repository querying JSON metrics and events."""

    def __init__(
        self,
        metrics_file: Path | str = "data/telemetry/system_metrics.json",
        events_file: Path | str = "data/telemetry/service_events.json",
    ):
        self.metrics_file = Path(metrics_file)
        self.events_file = Path(events_file)

    def get_metrics(self, cluster_id: Optional[str] = None) -> list[ServiceMetric]:
        if not self.metrics_file.exists():
            return []
        try:
            raw = json.loads(self.metrics_file.read_text(encoding="utf-8"))
            clusters = raw.get("clusters", [])
            metrics: list[ServiceMetric] = []
            for cluster in clusters:
                if cluster_id and cluster.get("cluster_id") != cluster_id:
                    continue
                for item in cluster.get("services", []):
                    metrics.append(ServiceMetric(**item))
            return metrics
        except Exception as e:
            raise RepositoryUnavailable(f"Failed to read metrics from {self.metrics_file}: {e}") from e

    def get_service_metric(self, service_name: str) -> Optional[ServiceMetric]:
        all_metrics = self.get_metrics()
        for metric in all_metrics:
            if metric.service_name.lower() == service_name.lower():
                return metric
        return None

    def get_events(self, service_name: Optional[str] = None, limit: int = 20) -> list[ServiceEvent]:
        if not self.events_file.exists():
            return []
        try:
            raw = json.loads(self.events_file.read_text(encoding="utf-8"))
            events = [ServiceEvent(**item) for item in raw]
            if service_name:
                events = [e for e in events if e.service.lower() == service_name.lower()]
            return events[:limit]
        except Exception as e:
            raise RepositoryUnavailable(f"Failed to read events from {self.events_file}: {e}") from e
