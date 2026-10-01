# 01 — System Architecture

## Overview

**AgentSwarm** implements a **hexagonal (ports & adapters) multi-agent architecture** cleanly decoupling five fundamental technologies into independent layers. Each layer communicates exclusively through well-defined interfaces, ensuring no technology leaks across boundaries.

```mermaid
graph TB
    subgraph Presentation["Presentation Layer"]
        UI["React + XYFlow Cockpit<br/><i>Port :8006 / Vite :5173</i>"]
        CLI["Terminal Chat CLI (Rich)"]
    end

    subgraph Orchestration["Orchestration Layer"]
        COORD["Coordinator Orchestrator<br/><i>smolagents + Ollama LLM</i>"]
    end

    subgraph Agents["Specialist Agent Swarm (Google A2A Protocol)"]
        direction LR
        ANL["Analyst Agent<br/><i>:8101</i>"]
        KNOW["Knowledge Agent<br/><i>:8102</i>"]
        EXEC["Executor Agent<br/><i>:8103</i>"]
        REV["Reviewer Agent<br/><i>:8104</i>"]
        CUST["Custom Agent<br/><i>:8105</i>"]
    end

    subgraph Tools["Tool Execution Layer (FastMCP)"]
        MCP["AgentSwarm FastMCP Server<br/><i>:8000 — 7 Tools + 1 Resource</i>"]
    end

    subgraph Application["Application Service Layer"]
        direction LR
        TS["TelemetryService"]
        KS["KnowledgeService"]
        AS["ActionService"]
        AudS["AuditService"]
    end

    subgraph Ports["Port Interfaces (Abstract)"]
        direction LR
        TR["TelemetryRepository"]
        KR["KnowledgeRepository"]
        TaskR["TaskRepository"]
        AD["ActionDispatcher"]
    end

    subgraph Adapters["Adapter Implementations"]
        direction LR
        JTR["JsonTelemetryRepository"]
        MKR["MarkdownKnowledgeRepository"]
        JTaskR["JsonTaskRepository"]
        MAD["MockActionDispatcher"]
    end

    subgraph Data["Persistent Data Layer"]
        direction LR
        D1[("data/telemetry/*.json")]
        D2[("data/knowledge/*.md")]
        D3[("data/tasks/*.json")]
    end

    UI --> COORD
    CLI --> COORD
    COORD -->|"A2A JSON-RPC :8101"| ANL
    COORD -->|"A2A JSON-RPC :8102"| KNOW
    COORD -->|"A2A JSON-RPC :8103"| EXEC
    COORD -->|"A2A JSON-RPC :8104"| REV
    COORD -->|"A2A JSON-RPC :8105"| CUST
    ANL -->|"FastMCP Tool Calls"| MCP
    KNOW -->|"FastMCP Tool Calls"| MCP
    EXEC -->|"FastMCP Tool Calls"| MCP
    REV -->|"FastMCP Tool Calls"| MCP
    CUST -->|"FastMCP Tool Calls"| MCP
    MCP --> TS & KS & AS & AudS
    TS --> TR
    KS --> KR
    AS --> AD
    AudS --> KR
    TR -.->|implements| JTR
    KR -.->|implements| MKR
    TaskR -.->|implements| JTaskR
    AD -.->|implements| MAD
    JTR --> D1
    MKR --> D2
    JTaskR --> D3
```

## Technology Stack

| Layer | Technology | Responsibility |
|:------|:-----------|:---------------|
| **Inference** | Ollama (OpenAI-compatible `/v1`) | Local or cloud LLM execution |
| **Agent Runtime** | HuggingFace `smolagents` | `ToolCallingAgent` structured tool calling |
| **Tool Protocol** | FastMCP (MCP Python SDK v2) | Standardized tool discovery & execution |
| **Agent Protocol** | Google A2A SDK | Inter-agent delegation & Agent Cards |
| **API** | FastAPI + Uvicorn | REST endpoints, SSE streaming |
| **Frontend** | React + XYFlow + Zustand | Real-time visual cockpit |
| **Data** | JSON flat files + Markdown SOPs | Portable, zero-infra data layer |

## Architectural Invariants

1. **Domain Independence** — Pure entities and value objects in `backend/domain/` have zero framework dependencies.
2. **Port-Driven Abstraction** — Application services depend strictly on abstract `Repository` interfaces defined in `backend/ports/`.
3. **No Coordinator Leakage** — The Coordinator communicates exclusively via Google A2A protocol, never importing specialist agent classes directly, never connecting to FastMCP tools directly, and never reading raw data files.
4. **Specialist Isolation** — Each specialist agent accesses only the FastMCP tools relevant to its domain. Specialist agents never import or call each other directly.
5. **Protocol Symmetry** — Every specialist agent follows an identical structural pattern: `agent.py`, `card.py`, `executor.py`, `server.py`.
