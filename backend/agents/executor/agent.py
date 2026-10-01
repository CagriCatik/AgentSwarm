"""Executor Agent specialist using smolagents ToolCallingAgent and FastMCP action tools."""

import json
import re
from typing import Any, Optional
from smolagents import ToolCallingAgent
from mcp.server.fastmcp import FastMCP

from backend.agents.shared.model_factory import create_ollama_model
from backend.agents.shared.mcp_factory import get_executor_mcp_tools
from backend.agents.shared.result_models import ExecutorResult
from backend.common.exceptions import ApplicationError
from backend.common.config import get_config

EXECUTOR_AGENT_SYSTEM_PROMPT = """You are an operational action execution specialist for the Agent Swarm.
Your responsibility is to execute system actions, dispatch jobs, and trigger infrastructure mutations safely.

Rules:
1. Identify the requested operational action type and target service.
2. Call execute_swarm_action with proper action_type (e.g. SCALE_SERVICE, CIRCUIT_BREAKER_TRIP, FAILOVER_TRIGGER, NOTIFY_STAKEHOLDERS, RESTART_POD).
3. Do not invent target services or parameters without basis.
4. When finished, call the tool 'final_answer' with the JSON dictionary:
{
  "action_id": "<action_id>",
  "action_type": "<action_type>",
  "status": "<SUCCESS|PENDING|FAILED>",
  "target": "<target_service>",
  "output_details": {
    "key": "value"
  },
  "summary": "<concise summary of action executed>"
}
"""


class ExecutorAgent:
    """Specialist agent focused on operational command execution and automated workflows."""

    def __init__(
        self,
        model: Optional[Any] = None,
        mcp_server: Optional[FastMCP] = None,
        max_steps: int = 6,
        system_prompt: Optional[str] = None,
    ):
        self.model = model or create_ollama_model()
        self.tools = get_executor_mcp_tools(mcp_server)
        cfg_prompt = get_config().prompts.executor_agent
        self._custom_system_prompt = system_prompt
        self.system_prompt = system_prompt or (cfg_prompt if cfg_prompt else EXECUTOR_AGENT_SYSTEM_PROMPT)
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
        cfg_prompt = get_config().prompts.executor_agent
        new_prompt = cfg_prompt if cfg_prompt else EXECUTOR_AGENT_SYSTEM_PROMPT
        if new_prompt != self.system_prompt:
            self.system_prompt = new_prompt
            self.agent.instructions = new_prompt
            if hasattr(self.agent, "memory") and hasattr(self.agent.memory, "system_prompt"):
                self.agent.memory.system_prompt.system_prompt = self.agent.initialize_system_prompt()

    def process_task(self, task_input: str) -> ExecutorResult:
        """Process incoming execution task and return structured ExecutorResult."""
        self._refresh_system_prompt_if_needed()

        prompt = (
            f"Execute operational action for task: '{task_input}'. "
            f"Call 'execute_swarm_action' with the target service and parameters. "
            f"Output strictly a valid JSON matching the requested schema via final_answer."
        )

        try:
            raw_output = self.agent.run(prompt)
            return self._parse_result(task_input, str(raw_output))
        except ApplicationError:
            raise
        except Exception as e:
            return self._deterministic_fallback(task_input, str(e))

    def _parse_result(self, task_input: str, raw_output: str) -> ExecutorResult:
        data = None
        json_match = re.search(r"\{[\s\S]*\}", raw_output)
        if json_match:
            try:
                data = json.loads(json_match.group(0))
            except Exception:
                data = None

        if isinstance(data, dict):
            return ExecutorResult(
                action_id=str(data.get("action_id", "ACT-AUTO")),
                action_type=str(data.get("action_type", "SCALE_SERVICE")),
                status=str(data.get("status", "SUCCESS")),
                target=str(data.get("target", "auth-service")),
                output_details=dict(data.get("output_details", {})),
                summary=str(data.get("summary", "Action executed successfully.")),
            )

        return self._deterministic_fallback(task_input)

    def _deterministic_fallback(self, task_input: str, error_detail: str = "") -> ExecutorResult:
        from backend.domain.action import ActionType
        from backend.mcp_server.dependencies import get_container
        container = get_container()

        target = "auth-service" if "auth" in task_input.lower() else "api-gateway"
        action_type = ActionType.SCALE_SERVICE if "scale" in task_input.lower() else ActionType.CIRCUIT_BREAKER_TRIP

        res = container.action_service.execute_action(
            action_type=action_type,
            target=target,
            parameters={"instances": 6, "threshold_pct": 5.0},
            requester="ExecutorAgent",
        )

        summary = res.summary
        if error_detail:
            summary += f" (Note: fallback mode due to: {error_detail[:60]})"

        return ExecutorResult(
            action_id=res.action_id,
            action_type=res.action_type.value,
            status=res.status.value,
            target=target,
            output_details=res.output_details,
            summary=summary,
        )
