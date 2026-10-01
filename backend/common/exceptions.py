"""Exception hierarchy for logistics-agent-lab."""

from typing import Optional


class ApplicationError(Exception):
    """Base exception for all application errors."""

    def __init__(self, message: str, details: Optional[dict] = None):
        super().__init__(message)
        self.message = message
        self.details = details or {}

    def to_dict(self) -> dict:
        return {
            "error_type": self.__class__.__name__,
            "message": self.message,
            "details": self.details,
        }


class ShipmentNotFound(ApplicationError):
    """Shipment could not be found."""
    pass


class InvalidShipmentId(ApplicationError):
    """Invalid shipment ID format."""
    pass


class RepositoryUnavailable(ApplicationError):
    """Repository storage/source is unavailable or corrupted."""
    pass


class SopNotFound(ApplicationError):
    """Requested SOP document not found."""
    pass


class McpUnavailable(ApplicationError):
    """MCP server or connection is unavailable."""
    pass


class AgentUnavailable(ApplicationError):
    """Specialist agent service or endpoint is unavailable."""
    pass


class AgentTimeout(ApplicationError):
    """Specialist agent request timed out."""
    pass


class InvalidAgentResponse(ApplicationError):
    """Agent returned an invalid, unparseable, or malformed response."""
    pass


class LlmUnavailable(ApplicationError):
    """Local LLM (Ollama) service is unreachable or returned an error."""
    pass
