"""Application service for system metrics and telemetry analysis."""

from typing import Optional
from backend.domain.telemetry import ServiceMetric, ServiceEvent, TelemetryAnalysis
from backend.ports.telemetry_repository import TelemetryRepository


class TelemetryService:
    """Business logic for evaluating service telemetry and detecting operational anomalies."""

    def __init__(self, repository: TelemetryRepository):
        self.repository = repository

    def get_metrics(self, cluster_id: Optional[str] = None) -> list[ServiceMetric]:
        return self.repository.get_metrics(cluster_id)

    def get_service_metric(self, service_name: str) -> Optional[ServiceMetric]:
        return self.repository.get_service_metric(service_name)

    def get_events(self, service_name: Optional[str] = None, limit: int = 20) -> list[ServiceEvent]:
        return self.repository.get_events(service_name=service_name, limit=limit)

    def analyze_system(self, cluster_id: Optional[str] = None) -> TelemetryAnalysis:
        metrics = self.repository.get_metrics(cluster_id)
        anomalies: list[str] = []
        findings: list[str] = []

        for m in metrics:
            if m.status != "HEALTHY" or m.anomaly_detected or m.error_rate_pct > 1.0 or m.cpu_usage_pct > 85.0:
                anomalies.append(m.service_name)
                findings.append(
                    f"{m.service_name}: Status={m.status}, CPU={m.cpu_usage_pct}%, "
                    f"p99={m.p99_latency_ms}ms, ErrorRate={m.error_rate_pct}% ({m.alert or 'Threshold breach'})"
                )

        if anomalies:
            summary = (
                f"Detected {len(anomalies)} degraded service(s) ({', '.join(anomalies)}) "
                f"out of {len(metrics)} total services."
            )
        else:
            summary = f"All {len(metrics)} evaluated services operating within nominal SLA thresholds."

        return TelemetryAnalysis(
            total_services=len(metrics),
            anomalies_detected=len(anomalies),
            affected_services=anomalies,
            findings=findings,
            summary=summary,
        )
