"""Domain models for Knowledge Base and documentation retrieval."""

from typing import Any
from pydantic import BaseModel, Field


class KnowledgeDoc(BaseModel):
    """Knowledge document or standard operating procedure."""

    document_id: str = Field(..., description="Unique document slug or ID")
    title: str = Field(..., description="Document title")
    category: str = Field(default="General", description="Knowledge category")
    content: str = Field(..., description="Markdown content")
    tags: list[str] = Field(default_factory=list, description="Keywords or search tags")
    metadata: dict[str, Any] = Field(default_factory=dict, description="Custom document attributes")


class KnowledgeSearchResult(BaseModel):
    """Single matching knowledge search result with relevance score."""

    document_id: str = Field(..., description="Referenced document ID")
    title: str = Field(..., description="Document title")
    score: float = Field(..., description="Relevance score between 0.0 and 1.0")
    excerpt: str = Field(..., description="Relevant text excerpt")
    tags: list[str] = Field(default_factory=list, description="Matching tags")


class KnowledgeSearchResponse(BaseModel):
    """List of search results returned from knowledge repository."""

    results: list[KnowledgeSearchResult] = Field(default_factory=list, description="Ranked matching documents")
    total: int = Field(default=0, description="Total matching documents found")
