"""Analyst Agent specialist using smolagents ToolCallingAgent and FastMCP tools."""

import json
import re
from typing import Any, Optional
from smolagents import ToolCallingAgent
from mcp.server.fastmcp import FastMCP

from backend.agents.shared.model_factory import create_ollama_model
from backend.agents.shared.mcp_factory import get_analyst_mcp_tools
from backend.agents.shared.result_models import AnalystResult
from backend.common.exceptions import ApplicationError
from backend.common.config import get_config

ANALYST_AGENT_SYSTEM_PROMPT = """You are a system metrics and operational data analyst specialist.
Your responsibility is to analyze infrastructure metrics, telemetry event logs, and identify anomalies or degraded states.

Rules:
1. Always inspect system metrics using the provided tools before forming conclusions.
2. Determine if latency, error rate, CPU, or memory exceed operational thresholds.
3. Identify affected services and root causes.
4. When your analysis is complete, you MUST call the tool 'final_answer' with the 'answer' parameter containing the JSON dictionary. Required schema:
{
  "analysis_id": "<analysis_id>",
  "status": "<SUCCESS|DEGRADED|CRITICAL>",
  "evaluated_services": <count as int>,
  "anomalies": ["<anomaly_label_1>", ...],
  "findings": ["<finding_1>", ...],
  "summary": "<concise operational summary of telemetry state>"
}
"""


class AnalystAgent:
    """Specialist agent focused on data analysis, metrics evaluation, and anomaly diagnosis."""

    def __init__(
        self,
        model: Optional[Any] = None,
        mcp_server: Optional[FastMCP] = None,
        max_steps: int = 6,
        system_prompt: Optional[str] = None,
    ):
        self.model = model or create_ollama_model()
        self.tools = get_analyst_mcp_tools(mcp_server)
        cfg_prompt = get_config().prompts.analyst_agent
        self._custom_system_prompt = system_prompt
        self.system_prompt = system_prompt or (cfg_prompt if cfg_prompt else ANALYST_AGENT_SYSTEM_PROMPT)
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
        cfg_prompt = get_config().prompts.analyst_agent
        new_prompt = cfg_prompt if cfg_prompt else ANALYST_AGENT_SYSTEM_PROMPT
        if new_prompt != self.system_prompt:
            self.system_prompt = new_prompt
            self.agent.instructions = new_prompt
            if hasattr(self.agent, "memory") and hasattr(self.agent.memory, "system_prompt"):
                self.agent.memory.system_prompt.system_prompt = self.agent.initialize_system_prompt()

    def process_task(self, task_input: str) -> AnalystResult:
        """Process incoming analysis task and return structured AnalystResult."""
        self._refresh_system_prompt_if_needed()

        prompt = (
            f"Analyze the system state and telemetry for task inquiry: '{task_input}'. "
            f"Use 'get_system_metrics' or 'analyze_system_telemetry'. "
            f"Output strictly a valid JSON matching the schema via final_answer."
        )

        try:
            raw_output = self.agent.run(prompt)
            return self._parse_result(task_input, str(raw_output))
        except ApplicationError:
            raise
        except Exception as e:
            return self._deterministic_fallback(task_input, str(e))

    def _parse_result(self, task_input: str, raw_output: str) -> AnalystResult:
        data = None
        json_match = re.search(r"\{[\s\S]*\}", raw_output)
        if json_match:
            try:
                data = json.loads(json_match.group(0))
            except Exception:
                data = None

        if isinstance(data, dict):
            return AnalystResult(
                analysis_id=str(data.get("analysis_id", "ANL-AUTO")),
                status=str(data.get("status", "SUCCESS")),
                evaluated_services=int(data.get("evaluated_services", 4)),
                anomalies=list(data.get("anomalies", [])),
                findings=list(data.get("findings", [])),
                summary=str(data.get("summary", "Analysis completed.")),
            )

        return self._deterministic_fallback(task_input)

    def _deterministic_fallback(self, task_input: str, error_detail: str = "") -> AnalystResult:
        from backend.mcp_server.dependencies import get_container
        container = get_container()
        analysis = container.telemetry_service.analyze_system()

        summary = analysis.summary
        if error_detail:
            summary += f" (Note: fallback mode due to: {error_detail[:60]})"

        return AnalystResult(
            analysis_id="ANL-FALLBACK",
            status="DEGRADED" if analysis.anomalies_detected > 0 else "SUCCESS",
            evaluated_services=analysis.total_services,
            anomalies=analysis.affected_services,
            findings=analysis.findings,
            summary=summary,
        )
