"""Stepwise Coordinator Orchestrator coordinating A2A specialist agents in AgentSwarm."""

import json
from typing import Any, Optional
from backend.common.config import get_config
from backend.common.logging import get_logger, OperationTimer
from backend.common.exceptions import ApplicationError
from backend.agents.coordinator.registry import AgentRegistry, AgentDescriptor
from backend.agents.coordinator.a2a_client import A2AClient
from backend.agents.coordinator.prompts import (
    COORDINATOR_SYSTEM_PROMPT,
    SYNTHESIS_USER_PROMPT_TEMPLATE,
)
from backend.agents.shared.model_factory import create_ollama_model

logger = get_logger("coordinator_orchestrator")


class CoordinatorOrchestrator:
    """Orchestrates controlled multi-agent workflows across A2A specialist agents."""

    def __init__(
        self,
        registry: Optional[AgentRegistry] = None,
        a2a_client: Optional[A2AClient] = None,
        model: Optional[Any] = None,
        model_name: Optional[str] = None,
    ):
        config = get_config()
        self.registry = registry or AgentRegistry()
        self._setup_default_registry(config)
        self.a2a_client = a2a_client or A2AClient()
        self.model = model
        self.model_name = model_name or config.ollama.model

    def set_model(self, model_name: str) -> None:
        """Switch the active Ollama model (local or cloud)."""
        self.model_name = model_name
        self.model = None

    def _setup_default_registry(self, config) -> None:
        """Register default A2A endpoints for standard swarm specialists."""
        if not self.registry.get("analyst"):
            self.registry.register(
                "analyst",
                AgentDescriptor(
                    name="Analyst Agent",
                    url=config.agents.analyst.url,
                    skills=["get_system_metrics", "analyze_system_telemetry"],
                    description="Analyzes telemetry metrics, service health, and isolates anomalies.",
                ),
            )
        if not self.registry.get("knowledge"):
            self.registry.register(
                "knowledge",
                AgentDescriptor(
                    name="Knowledge Agent",
                    url=config.agents.knowledge.url,
                    skills=["search_knowledge_base", "get_knowledge_document"],
                    description="Retrieves operational playbooks, enterprise policies, and standard guidelines.",
                ),
            )
        if not self.registry.get("executor"):
            self.registry.register(
                "executor",
                AgentDescriptor(
                    name="Executor Agent",
                    url=config.agents.executor.url,
                    skills=["execute_swarm_action"],
                    description="Executes operational actions, job dispatch, and automated mutations.",
                ),
            )
        if not self.registry.get("reviewer"):
            self.registry.register(
                "reviewer",
                AgentDescriptor(
                    name="Reviewer Agent",
                    url=config.agents.reviewer.url,
                    skills=["audit_compliance"],
                    description="Audits safety guardrails, RBAC compliance, and performs operational sign-off.",
                ),
            )
        if not self.registry.get("custom"):
            self.registry.register(
                "custom",
                AgentDescriptor(
                    name="Custom Blueprint Agent",
                    url=config.agents.custom.url,
                    skills=["custom_action", "blueprint_task"],
                    description="Developer blueprint template for creating domain-specific specialist agents.",
                ),
            )

    def request_analysis(self, task_input: str) -> dict[str, Any]:
        """Call Analyst Agent via A2A protocol to retrieve telemetry and anomaly diagnosis."""
        agent_desc = self.registry.get("analyst")
        if not agent_desc:
            raise ApplicationError("Analyst Agent not found in registry.")

        with OperationTimer(logger, "coordinator", "request_analysis", {"task": task_input}):
            return self.a2a_client.send_message(agent_desc.url, task_input)

    def request_knowledge(self, query: str) -> dict[str, Any]:
        """Call Knowledge Agent via A2A protocol to retrieve procedural playbooks and policies."""
        agent_desc = self.registry.get("knowledge")
        if not agent_desc:
            raise ApplicationError("Knowledge Agent not found in registry.")

        with OperationTimer(logger, "coordinator", "request_knowledge", {"query": query}):
            return self.a2a_client.send_message(agent_desc.url, query)

    def request_execution(self, task_input: str) -> dict[str, Any]:
        """Call Executor Agent via A2A protocol to dispatch operational actions."""
        agent_desc = self.registry.get("executor")
        if not agent_desc:
            raise ApplicationError("Executor Agent not found in registry.")

        with OperationTimer(logger, "coordinator", "request_execution", {"task": task_input}):
            return self.a2a_client.send_message(agent_desc.url, task_input)

    def request_review(self, subject: str) -> dict[str, Any]:
        """Call Reviewer Agent via A2A protocol to evaluate safety, RBAC, and risk level."""
        agent_desc = self.registry.get("reviewer")
        if not agent_desc:
            raise ApplicationError("Reviewer Agent not found in registry.")

        with OperationTimer(logger, "coordinator", "request_review", {"subject": subject}):
            return self.a2a_client.send_message(agent_desc.url, subject)

    def request_custom_action(self, task_input: str) -> dict[str, Any]:
        """Call Custom Blueprint Agent via A2A protocol."""
        agent_desc = self.registry.get("custom")
        if not agent_desc:
            raise ApplicationError("Custom Agent not found in registry.")

        with OperationTimer(logger, "coordinator", "request_custom_action", {"input": task_input}):
            return self.a2a_client.send_message(agent_desc.url, task_input)

    def build_final_context(
        self,
        analyst_data: Optional[dict[str, Any]] = None,
        knowledge_data: Optional[dict[str, Any]] = None,
        executor_data: Optional[dict[str, Any]] = None,
        reviewer_data: Optional[dict[str, Any]] = None,
    ) -> str:
        """Format specialist reports into a structured context string for synthesis."""
        sections: list[str] = []
        if analyst_data:
            sections.append(f"=== ANALYST AGENT REPORT ===\n{json.dumps(analyst_data, indent=2)}")
        if knowledge_data:
            sections.append(f"=== KNOWLEDGE AGENT REPORT ===\n{json.dumps(knowledge_data, indent=2)}")
        if executor_data:
            sections.append(f"=== EXECUTOR AGENT REPORT ===\n{json.dumps(executor_data, indent=2)}")
        if reviewer_data:
            sections.append(f"=== REVIEWER AGENT REPORT ===\n{json.dumps(reviewer_data, indent=2)}")
        return "\n\n".join(sections) if sections else "No specialist data available."

    def generate_final_answer(
        self,
        user_query: str,
        analyst_data: Optional[dict[str, Any]] = None,
        knowledge_data: Optional[dict[str, Any]] = None,
        executor_data: Optional[dict[str, Any]] = None,
        reviewer_data: Optional[dict[str, Any]] = None,
    ) -> str:
        """Use LLM or deterministic fallback to synthesize specialist findings into grounded user response."""
        reports_text = self.build_final_context(
            analyst_data, knowledge_data, executor_data, reviewer_data
        )

        cfg_prompts = get_config().prompts
        template = cfg_prompts.coordinator_synthesis_template or SYNTHESIS_USER_PROMPT_TEMPLATE
        sys_prompt = cfg_prompts.coordinator_system or COORDINATOR_SYSTEM_PROMPT

        try:
            prompt = template.format(user_query=user_query, specialist_reports=reports_text)
            model = self.model or create_ollama_model(model_id=self.model_name)
            messages = [
                {"role": "system", "content": sys_prompt},
                {"role": "user", "content": prompt},
            ]
            response = model(messages)
            text = getattr(response, "content", str(response)).strip()
            return text.replace("\u2011", "-")
        except Exception as e:
            logger.warning(f"Ollama synthesis failed or unavailable ({e}), using deterministic fallback.")
            return self._deterministic_fallback_answer(
                user_query, analyst_data, knowledge_data, executor_data, reviewer_data
            )

    def _deterministic_fallback_answer(
        self,
        user_query: str,
        analyst_data: Optional[dict[str, Any]] = None,
        knowledge_data: Optional[dict[str, Any]] = None,
        executor_data: Optional[dict[str, Any]] = None,
        reviewer_data: Optional[dict[str, Any]] = None,
    ) -> str:
        """Deterministic factual synthesis formatted with clean Markdown."""
        lines = [
            f"## AgentSwarm Resolution Overview",
            f"**Inquiry:** {user_query}\n",
        ]

        # 1. Analyst Findings
        if analyst_data:
            status = analyst_data.get("status", "SUCCESS")
            anomalies = analyst_data.get("anomalies", [])
            lines.append(f"### 1. Diagnostic Analysis (Analyst Agent)")
            lines.append(f"- **System Status:** `{status}`")
            lines.append(f"- **Evaluated Services:** {analyst_data.get('evaluated_services', 0)}")
            if anomalies:
                lines.append(f"- **Identified Anomalies:** {', '.join(anomalies)}")
            for f in analyst_data.get("findings", []):
                lines.append(f"- {f}")
            lines.append(f"- **Summary:** {analyst_data.get('summary')}\n")

        # 2. Knowledge Playbook
        if knowledge_data:
            title = knowledge_data.get("title", "Governing Guideline")
            doc_id = knowledge_data.get("document_id", "")
            lines.append(f"### 2. Operational Playbook (Knowledge Agent)")
            lines.append(f"- **Playbook Document:** `{title}` (`{doc_id}`)")
            lines.append(f"- **Category:** {knowledge_data.get('category', 'General')}")
            actions = knowledge_data.get("recommended_actions", [])
            if actions:
                lines.append(f"- **Prescribed Action Steps:**")
                for act in actions:
                    lines.append(f"  * {act}")
            lines.append(f"- **Summary:** {knowledge_data.get('summary')}\n")

        # 3. Action Execution
        if executor_data:
            lines.append(f"### 3. Executed Actions (Executor Agent)")
            lines.append(f"- **Action ID:** `{executor_data.get('action_id')}`")
            lines.append(f"- **Action Type:** `{executor_data.get('action_type')}`")
            lines.append(f"- **Target:** `{executor_data.get('target')}`")
            lines.append(f"- **Execution Status:** `{executor_data.get('status')}`")
            lines.append(f"- **Summary:** {executor_data.get('summary')}\n")

        # 4. Reviewer Sign-off
        if reviewer_data:
            passed = reviewer_data.get("passed", True)
            risk = reviewer_data.get("risk_level", "LOW")
            lines.append(f"### 4. Safety & Policy Audit (Reviewer Agent)")
            lines.append(f"- **Audit ID:** `{reviewer_data.get('audit_id')}`")
            lines.append(f"- **Audit Result:** `{'PASSED' if passed else 'FLAGGED'}`")
            lines.append(f"- **Overall Risk Level:** `{risk}`")
            for rec in reviewer_data.get("recommendations", []):
                lines.append(f"- **Recommendation:** {rec}")
            lines.append(f"- **Audit Summary:** {reviewer_data.get('summary')}\n")

        return "\n".join(lines)

    def run(self, user_query: str, callback: Optional[Any] = None) -> str:
        """Execute complete coordinator workflow across all specialist agents."""
        # Step 1: Analyst Agent via A2A
        if callback:
            callback(f"Delegating inquiry to Analyst Agent via A2A...")
        analyst_data = self.request_analysis(user_query)

        # Step 2: Knowledge Agent via A2A
        if callback:
            callback(f"Delegating to Knowledge Agent via A2A for playbooks...")
        knowledge_data = self.request_knowledge(user_query)

        # Step 3: Executor Agent via A2A
        if callback:
            callback(f"Delegating to Executor Agent via A2A for operational action...")
        executor_data = self.request_execution(user_query)

        # Step 4: Reviewer Agent via A2A
        if callback:
            callback(f"Delegating to Reviewer Agent via A2A for safety & compliance audit...")
        reviewer_data = self.request_review(user_query)

        # Step 5: Synthesize final answer
        if callback:
            callback(f"Synthesizing swarm advice with {self.model_name}...")
        return self.generate_final_answer(
            user_query, analyst_data, knowledge_data, executor_data, reviewer_data
        )
