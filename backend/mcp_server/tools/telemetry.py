"""FastMCP tool implementations for system metrics and telemetry analysis."""

from typing import Any
from backend.mcp_server.dependencies import get_container


def handle_get_system_metrics(cluster_id: str = "") -> dict[str, Any]:
    """Retrieve operational telemetry metrics for services."""
    container = get_container()
    cluster = cluster_id.strip() or None
    metrics = container.telemetry_service.get_metrics(cluster)
    events = container.telemetry_service.get_events(limit=10)
    return {
        "cluster_id": cluster or "all",
        "service_count": len(metrics),
        "metrics": [m.model_dump() for m in metrics],
        "recent_events": [e.model_dump() for e in events],
    }


def handle_analyze_system_telemetry(cluster_id: str = "") -> dict[str, Any]:
    """Perform deterministic anomaly diagnosis on service telemetry."""
    container = get_container()
    cluster = cluster_id.strip() or None
    analysis = container.telemetry_service.analyze_system(cluster)
    return analysis.model_dump()
