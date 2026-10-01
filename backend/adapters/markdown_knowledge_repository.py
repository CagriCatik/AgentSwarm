"""Markdown file adapter for KnowledgeRepository port."""

from pathlib import Path
import re
from typing import Optional
from backend.domain.knowledge import KnowledgeDoc, KnowledgeSearchResult, KnowledgeSearchResponse
from backend.ports.knowledge_repository import KnowledgeRepository
from backend.common.exceptions import RepositoryUnavailable


class MarkdownKnowledgeRepository(KnowledgeRepository):
    """File-backed knowledge repository loading markdown guidelines and playbooks."""

    def __init__(self, knowledge_dir: Path | str = "data/knowledge"):
        self.knowledge_dir = Path(knowledge_dir)

    def _ensure_dir(self) -> None:
        if not self.knowledge_dir.exists() or not self.knowledge_dir.is_dir():
            raise RepositoryUnavailable(f"Knowledge directory not found: {self.knowledge_dir}")

    def list_all(self) -> list[KnowledgeDoc]:
        self._ensure_dir()
        documents: list[KnowledgeDoc] = []
        for file in self.knowledge_dir.glob("*.md"):
            doc = self.get_by_id(file.stem)
            if doc:
                documents.append(doc)
        return documents

    def get_by_id(self, doc_id: str) -> Optional[KnowledgeDoc]:
        self._ensure_dir()
        clean_id = doc_id.replace(".md", "").strip()
        target_file = self.knowledge_dir / f"{clean_id}.md"
        if not target_file.exists():
            return None
        try:
            content = target_file.read_text(encoding="utf-8")
            title = clean_id.replace("_", " ").title()
            category = "General"
            tags: list[str] = []

            for line in content.splitlines():
                if line.startswith("# "):
                    title = line[2:].strip()
                elif line.lower().startswith("**category:**"):
                    category = line.split(":", 1)[1].strip()
                elif line.lower().startswith("**tags:**"):
                    raw_tags = line.split(":", 1)[1].strip()
                    tags = [t.strip() for t in raw_tags.split(",") if t.strip()]

            return KnowledgeDoc(
                document_id=clean_id,
                title=title,
                category=category,
                content=content,
                tags=tags,
            )
        except OSError as e:
            raise RepositoryUnavailable(f"Error reading document {clean_id}: {e}") from e

    def search(self, query: str, limit: int = 5) -> KnowledgeSearchResponse:
        self._ensure_dir()
        docs = self.list_all()
        query_terms = set(re.findall(r"\w+", query.lower()))
        results: list[KnowledgeSearchResult] = []

        for doc in docs:
            content_lower = doc.content.lower()
            title_lower = doc.title.lower()
            tag_terms = {t.lower() for t in doc.tags}

            matches = 0
            for term in query_terms:
                if term in title_lower:
                    matches += 3
                if term in tag_terms:
                    matches += 2
                if term in content_lower:
                    matches += 1

            if matches > 0:
                score = min(1.0, round(matches / max(len(query_terms) * 3, 1), 2))
                excerpt = ""
                for line in doc.content.splitlines():
                    if any(term in line.lower() for term in query_terms) and not line.startswith("#"):
                        excerpt = line.strip()
                        break
                if not excerpt:
                    excerpt = doc.content[:160].strip() + "..."

                results.append(KnowledgeSearchResult(
                    document_id=doc.document_id,
                    title=doc.title,
                    score=score,
                    excerpt=excerpt,
                    tags=doc.tags,
                ))

        results.sort(key=lambda x: x.score, reverse=True)
        return KnowledgeSearchResponse(results=results[:limit], total=len(results))
