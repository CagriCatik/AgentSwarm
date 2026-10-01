"""Agent Card for Knowledge Agent."""

from a2a.types import AgentCard, AgentSkill


def create_knowledge_agent_card() -> AgentCard:
    """Publish capabilities and skills of the Knowledge Agent according to A2A standard."""
    return AgentCard(
        name="Knowledge Agent",
        description="Searches knowledge base playbooks, policies, and standard guidelines.",
        version="0.2.0",
        skills=[
            AgentSkill(
                id="search_knowledge_base",
                name="search_knowledge_base",
                description="Searches knowledge base playbooks and guidelines for matching operational standards.",
            ),
            AgentSkill(
                id="get_knowledge_document",
                name="get_knowledge_document",
                description="Retrieves full text of operational playbooks and enterprise compliance standards.",
            ),
        ],
    )
