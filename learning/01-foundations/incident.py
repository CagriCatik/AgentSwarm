"""Deterministic incident classification: no I/O, model or framework."""
from dataclasses import dataclass
from enum import IntEnum
from math import isfinite
from typing import Any


class Severity(IntEnum):
    HEALTHY = 0
    DEGRADED = 1
    CRITICAL = 2


@dataclass(frozen=True)
class Metric:
    service: str
    error_rate_pct: float
    p99_latency_ms: float
    evidence_id: str


def _text(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a non-empty string")
    return value.strip()


def _number(value: Any, field: str, maximum: float | None = None) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{field} must be a number")
    try:
        valid = isfinite(value) and value >= 0
    except OverflowError:
        valid = False
    if not valid or (maximum is not None and value > maximum):
        raise ValueError(f"{field} is outside allowed bounds")
    return float(value)


def parse_metric(record: Any) -> Metric:
    if not isinstance(record, dict):
        raise ValueError("metric must be an object")
    required = {"service", "error_rate_pct", "p99_latency_ms", "evidence_id"}
    if set(record) != required:
        raise ValueError("metric must have exactly the required fields")
    return Metric(
        service=_text(record["service"], "service"),
        error_rate_pct=_number(record["error_rate_pct"], "error_rate_pct", 100),
        p99_latency_ms=_number(record["p99_latency_ms"], "p99_latency_ms"),
        evidence_id=_text(record["evidence_id"], "evidence_id"),
    )


def parse_metrics(payload: Any) -> tuple[Metric, ...]:
    if not isinstance(payload, list) or not payload:
        raise ValueError("telemetry must be a non-empty array")
    metrics = tuple(parse_metric(record) for record in payload)
    for field in ("service", "evidence_id"):
        values = [getattr(metric, field) for metric in metrics]
        if len(set(values)) != len(values):
            raise ValueError(f"duplicate {field}")
    return tuple(sorted(metrics, key=lambda metric: metric.service))


def classify(metric: Metric) -> Severity:
    if metric.error_rate_pct >= 5 or metric.p99_latency_ms >= 1000:
        return Severity.CRITICAL
    if metric.error_rate_pct >= 2 or metric.p99_latency_ms >= 500:
        return Severity.DEGRADED
    return Severity.HEALTHY


def build_report(payload: Any) -> dict[str, Any]:
    """Accept untrusted fixture data; emit observations without causal claims."""
    metrics = parse_metrics(payload)
    findings = [(metric, classify(metric)) for metric in metrics]
    return {
        "overall_severity": max(severity for _, severity in findings).name.lower(),
        "root_cause": "unconfirmed",
        "services": [
            {
                "service": metric.service,
                "severity": severity.name.lower(),
                "error_rate_pct": metric.error_rate_pct,
                "p99_latency_ms": metric.p99_latency_ms,
                "evidence_id": metric.evidence_id,
            }
            for metric, severity in findings
        ],
    }
