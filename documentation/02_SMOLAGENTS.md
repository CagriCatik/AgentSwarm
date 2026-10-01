# 02 — smolagents Integration

## Why smolagents?

HuggingFace's [`smolagents`](https://github.com/huggingface/smolagents) provides a lightweight, unopinionated agent runtime. **AgentSwarm** uses it as the execution engine inside every specialist agent to convert LLM reasoning into validated, structured tool calls.

## Agent Runtime Architecture

```mermaid
flowchart LR
    subgraph smolagents["smolagents Runtime"]
        TCA["ToolCallingAgent"]
        TOOLS["FastMCP-Bound Tool[]"]
        MODEL["OpenAIServerModel<br/><i>(Ollama /v1)</i>"]
    end

    TCA -->|"schema-validated calls"| TOOLS
    TCA -->|"LLM inference"| MODEL
    TOOLS -->|"execute via MCP"| MCP["AgentSwarm FastMCP Server"]
    MODEL -->|"HTTP POST"| OLLAMA["Ollama Endpoint"]

    style TCA fill:#1e293b,stroke:#818cf8,stroke-width:2px,color:#f8fafc
    style TOOLS fill:#1e293b,stroke:#f59e0b,stroke-width:1.5px,color:#f8fafc
    style MODEL fill:#1e293b,stroke:#34d399,stroke-width:1.5px,color:#f8fafc
```

## Key Design Decisions

### ToolCallingAgent over CodeAgent

AgentSwarm explicitly uses `ToolCallingAgent` (not `CodeAgent`) for all specialist agents. In enterprise production environments, arbitrary code execution introduces unacceptable security risk. Tool-calling enforces:

- **Strict schema validation** — Arguments are validated against Pydantic-derived schemas before execution.
- **Predictable JSON payloads** — No free-form Python code can run inside agent steps.
- **Auditable tool chains** — Every tool invocation produces a structured trace record.

### Dynamic Tool Binding via McpToolFactory

Tools are not statically hardcoded into agent classes. Instead, `McpToolFactory` in `backend/agents/shared/mcp_factory.py` dynamically translates discovered FastMCP tool definitions into `smolagents.Tool` instances at agent startup:

```mermaid
sequenceDiagram
    participant Agent as Specialist Agent
    participant Factory as McpToolFactory
    participant MCP as FastMCP Server

    Agent->>Factory: get_tools(filter=["get_system_metrics", ...])
    Factory->>MCP: List available MCP tools
    MCP-->>Factory: Tool schemas + descriptions
    Factory-->>Agent: smolagents.Tool[] instances with exact arg schemas
```

### Structured Result Extraction

Specialist agents parse raw LLM observations into validated Pydantic contracts before crossing boundaries:

| Agent | Pydantic Model | Key Fields |
|:------|:--------------|:-----------|
| Analyst Agent | `AnalystResult` | `service`, `status`, `anomaly_detected`, `key_metrics`, `root_cause`, `raw_evidence[]` |
| Knowledge Agent | `KnowledgeResult` | `query`, `matched_documents[]`, `extracted_rules[]`, `confidence`, `sop_reference` |
| Executor Agent | `ExecutorResult` | `action_id`, `action_type`, `target_service`, `status`, `execution_timestamp` |
| Reviewer Agent | `ReviewerResult` | `audit_id`, `target_component`, `compliant`, `risk_level`, `findings[]`, `remediation_steps[]` |
| Custom Agent | `CustomResult` | `agent_name`, `intent`, `processed`, `output_data`, `summary` |

These models are defined in `backend/agents/shared/result_models.py` and guarantee that no unstructured LLM text ever crosses agent boundaries.

## Model Swappability

The `ModelFactory` in `backend/agents/shared/model_factory.py` encapsulates all model instantiation. Switching between `qwen3.5:9b`, `gpt-oss:120b-cloud`, or any corporate LLM gateway requires only a config change — no domain or agent code modifications.
