"""Application service for Knowledge Base retrieval."""

from typing import Optional
from backend.domain.knowledge import KnowledgeDoc, KnowledgeSearchResponse
from backend.ports.knowledge_repository import KnowledgeRepository


class KnowledgeService:
    """Business logic for searching and loading knowledge base documents."""

    def __init__(self, repository: KnowledgeRepository):
        self.repository = repository

    def search_knowledge(self, query: str, limit: int = 5) -> KnowledgeSearchResponse:
        return self.repository.search(query, limit=limit)

    def get_document(self, doc_id: str) -> Optional[KnowledgeDoc]:
        return self.repository.get_by_id(doc_id)
