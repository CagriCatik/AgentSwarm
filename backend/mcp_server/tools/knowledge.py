"""FastMCP tool implementations for Knowledge Base queries."""

from typing import Any
from backend.mcp_server.dependencies import get_container


def handle_search_knowledge_base(query: str, limit: int = 5) -> dict[str, Any]:
    """Search knowledge documents matching the query."""
    container = get_container()
    res = container.knowledge_service.search_knowledge(query, limit=limit)
    return {
        "query": query,
        "total": res.total,
        "results": [r.model_dump() for r in res.results],
    }


def handle_get_knowledge_document(document_id: str) -> dict[str, Any]:
    """Fetch full markdown content of a specific document."""
    container = get_container()
    doc = container.knowledge_service.get_document(document_id)
    if not doc:
        return {"error": f"Document '{document_id}' not found", "found": False}
    return {
        "found": True,
        "document": doc.model_dump(),
    }
