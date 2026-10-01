"""Port interface for Knowledge Base Repository."""

from abc import ABC, abstractmethod
from typing import Optional
from backend.domain.knowledge import KnowledgeDoc, KnowledgeSearchResponse


class KnowledgeRepository(ABC):
    """Abstract port for accessing knowledge base documents."""

    @abstractmethod
    def get_by_id(self, doc_id: str) -> Optional[KnowledgeDoc]:
        """Fetch a document by its unique document_id."""
        pass

    @abstractmethod
    def search(self, query: str, limit: int = 5) -> KnowledgeSearchResponse:
        """Search knowledge documents by keyword or semantic relevance."""
        pass

    @abstractmethod
    def list_all(self) -> list[KnowledgeDoc]:
        """List all available knowledge documents."""
        pass
