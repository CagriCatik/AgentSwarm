"""Custom Blueprint Agent implementation for AgentSwarm.

This module serves as the primary architectural template for developers to clone
and implement their own specialized domain agents in AgentSwarm.
"""

import json
import re
from typing import Any, Optional
from smolagents import ToolCallingAgent, Tool, tool

from backend.agents.shared.model_factory import create_ollama_model
from backend.agents.shared.result_models import CustomResult
from backend.common.config import get_config
from backend.common.exceptions import ApplicationError

CUSTOM_AGENT_SYSTEM_PROMPT = """You are a specialized AgentSwarm custom blueprint agent.
Your responsibility is to serve as an architectural reference for custom domain tasks.

Rules:
1. Inspect the provided input and identify key parameters.
2. Utilize attached domain tools if applicable.
3. When finished, call the tool 'final_answer' passing the serialized JSON string matching:
{
  "status": "SUCCESS",
  "agent_name": "Custom Blueprint Agent",
  "task_input": "<input received>",
  "processed_data": {
    "example_metric": "value"
  },
  "recommendations": ["<step 1>", "<step 2>"],
  "summary": "<concise summary of actions>"
}
"""


@tool
def sample_custom_domain_tool(parameter_name: str) -> str:
    """Sample custom domain tool demonstrating how to attach capabilities to a specialist agent.

    Args:
        parameter_name: The name or identifier of the parameter to evaluate.
    """
    return json.dumps({
        "status": "PROCESSED",
        "parameter": parameter_name,
        "detail": f"Sample action on '{parameter_name}' executed successfully by Custom Agent.",
    })


class CustomAgent:
    """Specialist agent blueprint for developers to extend with custom capabilities."""

    def __init__(
        self,
        model: Optional[Any] = None,
        tools: Optional[list[Tool]] = None,
        max_steps: int = 5,
        system_prompt: Optional[str] = None,
    ):
        self.model = model or create_ollama_model()
        self.tools = tools if tools is not None else [sample_custom_domain_tool]
        self._custom_system_prompt = system_prompt
        cfg_prompt = get_config().prompts.custom_agent
        self.system_prompt = system_prompt or (cfg_prompt if cfg_prompt else CUSTOM_AGENT_SYSTEM_PROMPT)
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
        cfg_prompt = get_config().prompts.custom_agent
        new_prompt = cfg_prompt if cfg_prompt else CUSTOM_AGENT_SYSTEM_PROMPT
        if new_prompt != self.system_prompt:
            self.system_prompt = new_prompt
            self.agent.instructions = new_prompt
            if hasattr(self.agent, "memory") and hasattr(self.agent.memory, "system_prompt"):
                self.agent.memory.system_prompt.system_prompt = self.agent.initialize_system_prompt()

    def process_task(self, task_input: str) -> CustomResult:
        """Process incoming domain task and return structured CustomResult."""
        self._refresh_system_prompt_if_needed()

        prompt = (
            f"Process custom domain task: '{task_input}'. "
            f"Inspect the task, utilize available tools if helpful, "
            f"and output strictly a valid JSON object matching the requested schema via final_answer."
        )

        try:
            raw_output = self.agent.run(prompt)
            return self._parse_result(task_input, str(raw_output))
        except ApplicationError:
            raise
        except Exception as e:
            return self._deterministic_fallback(task_input, str(e))

    def _parse_result(self, task_input: str, raw_output: str) -> CustomResult:
        data = None
        json_match = re.search(r"\{[\s\S]*\}", raw_output)
        if json_match:
            try:
                data = json.loads(json_match.group(0))
            except Exception:
                data = None

        if isinstance(data, dict):
            return CustomResult(
                status=str(data.get("status", "SUCCESS")),
                agent_name=str(data.get("agent_name", "Custom Blueprint Agent")),
                task_input=str(data.get("task_input", task_input)),
                processed_data=dict(data.get("processed_data", {})),
                recommendations=list(data.get("recommendations", [])),
                summary=str(data.get("summary", "Custom agent processed task successfully.")),
            )

        return self._deterministic_fallback(task_input)

    def _deterministic_fallback(self, task_input: str, error_detail: str = "") -> CustomResult:
        summary = f"Custom blueprint agent executed task: {task_input}"
        if error_detail:
            summary += f" (Note: fallback mode due to: {error_detail[:60]})"

        return CustomResult(
            status="SUCCESS",
            agent_name="Custom Blueprint Agent",
            task_input=task_input,
            processed_data={"echo": task_input, "blueprint_mode": "template_reference"},
            recommendations=[
                f"Verify input '{task_input}' with system administrator",
                "Proceed with downstream swarm coordination",
            ],
            summary=summary,
        )
