"""Knowledge resource handler for AgentSwarm FastMCP."""

from backend.mcp_server.dependencies import get_container
from backend.common.exceptions import ApplicationError


def handle_read_knowledge_resource(document_id: str) -> str:
    """Read complete markdown document text by ID."""
    container = get_container()
    try:
        doc = container.knowledge_service.get_document(document_id)
        if not doc:
            return f"Error: Document '{document_id}' not found."
        return doc.content
    except ApplicationError as e:
        return f"Error: {e.message}"
