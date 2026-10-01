"""FastMCP tool implementations for compliance and safety audit."""

from typing import Any
from backend.mcp_server.dependencies import get_container


def handle_audit_compliance(subject: str, context: dict[str, Any] | None = None) -> dict[str, Any]:
    """Evaluate compliance and risk assessment for a proposed action or subject."""
    container = get_container()
    report = container.audit_service.evaluate_compliance(subject, context=context or {})
    return report.model_dump()
