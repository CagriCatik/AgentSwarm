"""A2A Agent Registry for discovery and capabilities tracking."""

from typing import Optional
from pydantic import BaseModel, Field


class AgentDescriptor(BaseModel):
    """Metadata and capabilities of a registered A2A agent."""
    name: str
    url: str
    skills: list[str] = Field(default_factory=list)
    description: str = ""


class AgentRegistry:
    """Maintains known A2A endpoints and resolved Agent Cards."""

    def __init__(self):
        self._agents: dict[str, AgentDescriptor] = {}

    def register(self, agent_key: str, descriptor: AgentDescriptor) -> None:
        """Register an agent descriptor under a canonical key."""
        self._agents[agent_key] = descriptor

    def get(self, agent_key: str) -> Optional[AgentDescriptor]:
        """Retrieve registered agent by key (e.g. 'shipment' or 'knowledge')."""
        return self._agents.get(agent_key)

    def list_agents(self) -> list[AgentDescriptor]:
        """List all currently registered agents."""
        return list(self._agents.values())

    def find_by_skill(self, skill_name: str) -> Optional[AgentDescriptor]:
        """Find an agent declaring the requested capability skill."""
        for desc in self._agents.values():
            if skill_name in desc.skills:
                return desc
        return None
