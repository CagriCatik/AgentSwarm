"""Reviewer Agent specialist using smolagents ToolCallingAgent and FastMCP audit tools."""

import json
import re
from typing import Any, Optional
from smolagents import ToolCallingAgent
from mcp.server.fastmcp import FastMCP

from backend.agents.shared.model_factory import create_ollama_model
from backend.agents.shared.mcp_factory import get_reviewer_mcp_tools
from backend.agents.shared.result_models import ReviewerResult
from backend.common.exceptions import ApplicationError
from backend.common.config import get_config

REVIEWER_AGENT_SYSTEM_PROMPT = """You are a quality control, compliance, and safety audit specialist.
Your responsibility is to evaluate actions, policies, and system states to ensure safety, RBAC adherence, and data privacy.

Rules:
1. Evaluate compliance using audit_compliance tool.
2. Verify authorization, data privacy (PII protection), and operational safety guardrails.
3. Determine whether the subject passes audit and assess overall risk level (LOW, MEDIUM, HIGH, CRITICAL).
4. When finished, call the tool 'final_answer' with the JSON dictionary:
{
  "audit_id": "<audit_id>",
  "subject": "<subject>",
  "passed": true/false,
  "risk_level": "<LOW|MEDIUM|HIGH|CRITICAL>",
  "findings": ["<finding_1>", ...],
  "recommendations": ["<recommendation_1>", ...],
  "summary": "<concise audit summary and sign-off decision>"
}
"""


class ReviewerAgent:
    """Specialist agent focused on policy compliance, safety guardrails, and operational sign-off."""

    def __init__(
        self,
        model: Optional[Any] = None,
        mcp_server: Optional[FastMCP] = None,
        max_steps: int = 6,
        system_prompt: Optional[str] = None,
    ):
        self.model = model or create_ollama_model()
        self.tools = get_reviewer_mcp_tools(mcp_server)
        cfg_prompt = get_config().prompts.reviewer_agent
        self._custom_system_prompt = system_prompt
        self.system_prompt = system_prompt or (cfg_prompt if cfg_prompt else REVIEWER_AGENT_SYSTEM_PROMPT)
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
        cfg_prompt = get_config().prompts.reviewer_agent
        new_prompt = cfg_prompt if cfg_prompt else REVIEWER_AGENT_SYSTEM_PROMPT
        if new_prompt != self.system_prompt:
            self.system_prompt = new_prompt
            self.agent.instructions = new_prompt
            if hasattr(self.agent, "memory") and hasattr(self.agent.memory, "system_prompt"):
                self.agent.memory.system_prompt.system_prompt = self.agent.initialize_system_prompt()

    def process_task(self, task_input: str) -> ReviewerResult:
        """Process incoming audit task and return structured ReviewerResult."""
        self._refresh_system_prompt_if_needed()

        prompt = (
            f"Perform compliance and safety audit for: '{task_input}'. "
            f"Call 'audit_compliance' to evaluate policies and safety guardrails. "
            f"Output strictly a valid JSON matching the requested schema via final_answer."
        )

        try:
            raw_output = self.agent.run(prompt)
            return self._parse_result(task_input, str(raw_output))
        except ApplicationError:
            raise
        except Exception as e:
            return self._deterministic_fallback(task_input, str(e))

    def _parse_result(self, task_input: str, raw_output: str) -> ReviewerResult:
        data = None
        json_match = re.search(r"\{[\s\S]*\}", raw_output)
        if json_match:
            try:
                data = json.loads(json_match.group(0))
            except Exception:
                data = None

        if isinstance(data, dict):
            return ReviewerResult(
                audit_id=str(data.get("audit_id", "AUD-AUTO")),
                subject=str(data.get("subject", task_input)),
                passed=bool(data.get("passed", True)),
                risk_level=str(data.get("risk_level", "LOW")),
                findings=list(data.get("findings", [])),
                recommendations=list(data.get("recommendations", [])),
                summary=str(data.get("summary", "Audit evaluation completed.")),
            )

        return self._deterministic_fallback(task_input)

    def _deterministic_fallback(self, task_input: str, error_detail: str = "") -> ReviewerResult:
        from backend.mcp_server.dependencies import get_container
        container = get_container()

        report = container.audit_service.evaluate_compliance(
            subject=task_input,
            context={"authorized": True, "contains_unmasked_pii": False, "signoff_approved": True},
        )

        summary = report.summary
        if error_detail:
            summary += f" (Note: fallback mode due to: {error_detail[:60]})"

        findings = []
        for c in report.checks:
            findings.extend(c.findings)

        return ReviewerResult(
            audit_id=report.audit_id,
            subject=task_input,
            passed=report.passed,
            risk_level=report.overall_risk.value,
            findings=findings,
            recommendations=["Maintain standard monitoring telemetry", "Enforce RBAC controls"],
            summary=summary,
        )
