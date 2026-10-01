"""A2A AgentExecutor implementation for Knowledge Agent."""

import json
from typing import Optional
from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from a2a.types import Message, Part, Role
from backend.agents.knowledge.agent import KnowledgeAgent


class KnowledgeAgentExecutor(AgentExecutor):
    """Executes procedural guidance queries via A2A protocol."""

    def __init__(self, agent: Optional[KnowledgeAgent] = None):
        self.agent = agent or KnowledgeAgent()

    async def execute(self, context: RequestContext, event_queue: EventQueue) -> None:
        """Process incoming issue code or description, search SOP, and enqueue response."""
        user_input = context.get_user_input()
        issue_code = user_input.strip()
        if issue_code.startswith("{"):
            try:
                data = json.loads(issue_code)
                issue_code = data.get("issue_code", issue_code)
            except Exception:
                pass

        # Execute agent procedure recommendation
        result = self.agent.recommend_procedure(issue_code)

        # Enqueue response message
        msg = Message(
            role=Role.ROLE_AGENT,
            parts=[Part(text=result.model_dump_json())],
        )
        await event_queue.enqueue_event(msg)

    async def cancel(self, context: RequestContext, event_queue: EventQueue) -> None:
        """Handle cancellation gracefully."""
        msg = Message(
            role=Role.ROLE_AGENT,
            parts=[Part(text=json.dumps({"status": "CANCELLED"}))],
        )
        await event_queue.enqueue_event(msg)
