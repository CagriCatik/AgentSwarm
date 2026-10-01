"""Knowledge Agent specialist using smolagents ToolCallingAgent and FastMCP search tools."""

import json
import re
from typing import Any, Optional
from smolagents import ToolCallingAgent
from mcp.server.fastmcp import FastMCP

from backend.agents.shared.model_factory import create_ollama_model
from backend.agents.shared.mcp_factory import get_knowledge_mcp_tools
from backend.agents.shared.result_models import KnowledgeResult
from backend.common.exceptions import ApplicationError
from backend.common.config import get_config

KNOWLEDGE_AGENT_SYSTEM_PROMPT = """You are an enterprise knowledge and standard operating procedures specialist.
You answer inquiries strictly using the available knowledge base guidelines, playbooks, and policies.

Rules:
1. Search relevant documents using search_knowledge_base or get_knowledge_document.
2. Select the best matching procedure or policy for the task inquiry.
3. Do not invent procedures or recommended actions.
4. When finished, call the tool 'final_answer' with the JSON dictionary:
{
  "query": "<inquiry_text>",
  "document_id": "<document_id>",
  "title": "<document_title>",
  "category": "<document_category>",
  "recommended_actions": [
    "<action_step_1>",
    "<action_step_2>"
  ],
  "source": "swarm://knowledge/<document_id>",
  "summary": "<concise summary of guidance>"
}
"""


class KnowledgeAgent:
    """Specialist agent focused on playbooks, policy retrieval, and RAG search."""

    def __init__(
        self,
        model: Optional[Any] = None,
        mcp_server: Optional[FastMCP] = None,
        max_steps: int = 6,
        system_prompt: Optional[str] = None,
    ):
        self.model = model or create_ollama_model()
        self.tools = get_knowledge_mcp_tools(mcp_server)
        cfg_prompt = get_config().prompts.knowledge_agent
        self._custom_system_prompt = system_prompt
        self.system_prompt = system_prompt or (cfg_prompt if cfg_prompt else KNOWLEDGE_AGENT_SYSTEM_PROMPT)
        self.agent = ToolCallingAgent(
            tools=self.tools,
            model=self.model,
            instructions=self.system_prompt,
            max_steps=max_steps,
        )

    def _refresh_system_prompt_if_needed(self) -> None:
        """Dynamically refresh smolagents instructions if config.yaml was updated."""
        if self._custom_system_prompt:
            return
        cfg_prompt = get_config().prompts.knowledge_agent
        new_prompt = cfg_prompt if cfg_prompt else KNOWLEDGE_AGENT_SYSTEM_PROMPT
        if new_prompt != self.system_prompt:
            self.system_prompt = new_prompt
            self.agent.instructions = new_prompt
            if hasattr(self.agent, "memory") and hasattr(self.agent.memory, "system_prompt"):
                self.agent.memory.system_prompt.system_prompt = self.agent.initialize_system_prompt()

    def process_task(self, query: str) -> KnowledgeResult:
        """Process incoming query and return structured KnowledgeResult."""
        self._refresh_system_prompt_if_needed()

        prompt = (
            f"Search knowledge base guidelines for inquiry: '{query}'. "
            f"Use search_knowledge_base to find the most relevant policy or playbook. "
            f"Output strictly a valid JSON matching the requested schema via final_answer."
        )

        try:
            raw_output = self.agent.run(prompt)
            return self._parse_result(query, str(raw_output))
        except ApplicationError:
            raise
        except Exception as e:
            return self._deterministic_fallback(query, str(e))

    def _parse_result(self, query: str, raw_output: str) -> KnowledgeResult:
        data = None
        json_match = re.search(r"\{[\s\S]*\}", raw_output)
        if json_match:
            try:
                data = json.loads(json_match.group(0))
            except Exception:
                data = None

        if isinstance(data, dict):
            doc_id = str(data.get("document_id", "incident_response_playbook"))
            return KnowledgeResult(
                query=str(data.get("query", query)),
                document_id=doc_id,
                title=str(data.get("title", doc_id.replace("_", " ").title())),
                category=str(data.get("category", "Operational Guideline")),
                recommended_actions=list(data.get("recommended_actions", [])),
                source=str(data.get("source", f"swarm://knowledge/{doc_id}")),
                summary=str(data.get("summary", "Knowledge playbook identified.")),
            )

        return self._deterministic_fallback(query)

    def _deterministic_fallback(self, query: str, error_detail: str = "") -> KnowledgeResult:
        from backend.mcp_server.dependencies import get_container
        container = get_container()
        res = container.knowledge_service.search_knowledge(query, limit=1)

        if res.results:
            match = res.results[0]
            doc = container.knowledge_service.get_document(match.document_id)
            doc_id = match.document_id
            title = match.title
            category = doc.category if doc else "General"
            actions = ["Inspect system logs and telemetry", "Execute playbook mitigation"]
            summary = f"Playbook identified: {title} ({match.excerpt})"
        else:
            doc_id = "incident_response_playbook"
            title = "Service Incident Response & Triage"
            category = "Incident Management"
            actions = [
                "Inspect error rate and latency metrics across service nodes",
                "Activate circuit breakers or trigger scale-out",
                "Publish operational broadcast to stakeholders",
            ]
            summary = "Default operational incident response playbook applied."

        if error_detail:
            summary += f" (Note: fallback mode due to: {error_detail[:60]})"

        return KnowledgeResult(
            query=query,
            document_id=doc_id,
            title=title,
            category=category,
            recommended_actions=actions,
            source=f"swarm://knowledge/{doc_id}",
            summary=summary,
        )

    def recommend_procedure(self, query: str) -> KnowledgeResult:
        """Alias for process_task to satisfy A2A executor interface."""
        return self.process_task(query)
