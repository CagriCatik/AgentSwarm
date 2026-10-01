"""Unit tests for config, logging, and exceptions in AgentSwarm."""

import pytest
import backend.common.config as config_module
from backend.common.config import load_config, get_config
from backend.common.logging import (
    setup_logging,
    get_logger,
    set_trace_id,
    get_trace_id,
    OperationTimer,
)
from backend.common.exceptions import (
    ApplicationError,
    McpUnavailable,
)


def test_load_config():
    config = load_config(force_reload=True)
    assert config.ollama.base_url == "http://localhost:11434"
    assert config.mcp.port == 8000
    assert config.agents.analyst.port == 8101
    assert config.agents.knowledge.port == 8102
    assert config.agents.executor.port == 8103
    assert config.agents.reviewer.port == 8104
    assert config.agents.custom.port == 8105
    assert "data/knowledge" in config.data.knowledge
    assert "system metrics and operational data analyst" in config.prompts.analyst_agent
    assert "enterprise knowledge and standard operating procedures" in config.prompts.knowledge_agent
    assert "Chief Coordinator of AgentSwarm" in config.prompts.coordinator_system


def test_logging_trace():
    setup_logging()
    logger = get_logger("test_logger")
    tid = set_trace_id("test-1234")
    assert get_trace_id() == "test-1234"

    with OperationTimer(logger, "test_comp", "test_op"):
        pass


def test_exceptions_to_dict():
    err = McpUnavailable("MCP tool server unavailable", details={"port": 8000})
    assert isinstance(err, ApplicationError)
    d = err.to_dict()
    assert d["error_type"] == "McpUnavailable"
    assert "unavailable" in d["message"]
    assert d["details"]["port"] == 8000


def test_prompts_loaded_into_all_specialist_agents():
    from backend.agents.analyst.agent import AnalystAgent
    from backend.agents.knowledge.agent import KnowledgeAgent
    from backend.agents.executor.agent import ExecutorAgent
    from backend.agents.reviewer.agent import ReviewerAgent
    from backend.agents.custom.agent import CustomAgent

    cfg = get_config(force_reload=True)

    anl = AnalystAgent()
    kno = KnowledgeAgent()
    exe = ExecutorAgent()
    rev = ReviewerAgent()
    cst = CustomAgent()

    # Verify each agent's system prompt matches config.yaml exactly
    assert anl.system_prompt == cfg.prompts.analyst_agent
    assert kno.system_prompt == cfg.prompts.knowledge_agent
    assert exe.system_prompt == cfg.prompts.executor_agent
    assert rev.system_prompt == cfg.prompts.reviewer_agent
    assert cst.system_prompt == cfg.prompts.custom_agent

    # Verify instructions and smolagent memory contain the prompt
    assert cfg.prompts.analyst_agent in anl.agent.memory.system_prompt.system_prompt
    assert cfg.prompts.knowledge_agent in kno.agent.memory.system_prompt.system_prompt
    assert cfg.prompts.executor_agent in exe.agent.memory.system_prompt.system_prompt
    assert cfg.prompts.reviewer_agent in rev.agent.memory.system_prompt.system_prompt
    assert cfg.prompts.custom_agent in cst.agent.memory.system_prompt.system_prompt


def test_dynamic_prompt_propagation_when_config_updated():
    from backend.agents.analyst.agent import AnalystAgent
    from backend.agents.knowledge.agent import KnowledgeAgent

    anl = AnalystAgent()
    kno = KnowledgeAgent()

    cfg = get_config()
    old_anl_prompt = cfg.prompts.analyst_agent
    old_kno_prompt = cfg.prompts.knowledge_agent

    try:
        cfg.prompts.analyst_agent = "CUSTOM MODIFIED ANALYST PROMPT FOR AUDIT"
        cfg.prompts.knowledge_agent = "CUSTOM MODIFIED KNOWLEDGE PROMPT FOR AUDIT"

        anl._refresh_system_prompt_if_needed()
        kno._refresh_system_prompt_if_needed()

        assert anl.system_prompt == "CUSTOM MODIFIED ANALYST PROMPT FOR AUDIT"
        assert anl.agent.instructions == "CUSTOM MODIFIED ANALYST PROMPT FOR AUDIT"
        assert "CUSTOM MODIFIED ANALYST PROMPT FOR AUDIT" in anl.agent.memory.system_prompt.system_prompt

        assert kno.system_prompt == "CUSTOM MODIFIED KNOWLEDGE PROMPT FOR AUDIT"
        assert kno.agent.instructions == "CUSTOM MODIFIED KNOWLEDGE PROMPT FOR AUDIT"
        assert "CUSTOM MODIFIED KNOWLEDGE PROMPT FOR AUDIT" in kno.agent.memory.system_prompt.system_prompt
    finally:
        cfg.prompts.analyst_agent = old_anl_prompt
        cfg.prompts.knowledge_agent = old_kno_prompt
