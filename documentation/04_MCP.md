# 04 — Model Context Protocol (MCP)

## Purpose

The **Model Context Protocol (MCP)** standardizes how agents discover and invoke operational tools. **AgentSwarm** uses the MCP Python SDK v2 with `FastMCP` to decouple agents from backend data sources and application services.

## MCP Server Architecture

```mermaid
flowchart TD
    subgraph MCPServer["AgentSwarm FastMCP Server (:8000)"]
        direction TB
        REG["Tool & Resource Registry"]

        subgraph Tools["Registered Tools (7)"]
            direction LR
            T1["search_knowledge_base"]
            T2["get_knowledge_document"]
            T3["get_system_metrics"]
            T4["analyze_system_telemetry"]
            T5["execute_swarm_action"]
            T6["audit_compliance"]
            T7["get_swarm_health"]
        end

        subgraph Resources["Registered Resources (1)"]
            R1["swarm://knowledge/{document_id}"]
        end
    end

    subgraph AppServices["Application Services"]
        KS["KnowledgeService"]
        TS["TelemetryService"]
        AS["ActionService"]
        AudS["AuditService"]
    end

    T1 --> KS
    T2 --> KS
    T3 --> TS
    T4 --> TS
    T5 --> AS
    T6 --> AudS
    T7 --> TS
    R1 --> KS

    style MCPServer fill:#1e293b,stroke:#f59e0b,stroke-width:2px,color:#f8fafc
```

## Tool Catalog

| Tool | Arguments | Returns | Application Service |
|:-----|:----------|:--------|:-------------------|
| `search_knowledge_base` | `query: str, limit: int` | Matched knowledge documents & scores | `KnowledgeService` |
| `get_knowledge_document` | `document_id: str` | Full markdown content of document | `KnowledgeService` |
| `get_system_metrics` | `cluster_id: str` | Service telemetry metrics & operational logs | `TelemetryService` |
| `analyze_system_telemetry` | `cluster_id: str` | Anomaly diagnosis & health status | `TelemetryService` |
| `execute_swarm_action` | `action_type, target, parameters, requester` | Action ID, status, and execution details | `ActionService` |
| `audit_compliance` | `subject: str, context: dict` | Audit report, risk level, and findings | `AuditService` |
| `get_swarm_health` | _none_ | AgentSwarm cluster health & service topology | FastMCP Core |

## Resource

| URI Pattern | Description |
|:------------|:------------|
| `swarm://knowledge/{document_id}` | Direct URI read of markdown knowledge documents |

## Agent-to-Tool Mapping

Each specialist agent accesses only the FastMCP tools relevant to its domain:

```mermaid
flowchart LR
    ANL["Analyst Agent"] -->|"filtered tools"| T1["get_system_metrics<br/>analyze_system_telemetry"]
    KNOW["Knowledge Agent"] -->|"filtered tools"| T2["search_knowledge_base<br/>get_knowledge_document"]
    EXEC["Executor Agent"] -->|"filtered tools"| T3["execute_swarm_action"]
    REV["Reviewer Agent"] -->|"filtered tools"| T4["audit_compliance"]

    T1 --> MCP["AgentSwarm FastMCP Server :8000"]
    T2 --> MCP
    T3 --> MCP
    T4 --> MCP
```

## Core Rule

MCP tool handlers in `backend/mcp_server/tools/` are **thin adapters** around `ApplicationService` methods. No business logic lives inside MCP route handlers — they only translate MCP call signatures into application service invocations and format return values.
