# AgentSwarm

> **AgentSwarm** is a production-grade, modular reference architecture and template for enterprise multi-agent systems. Built with **HuggingFace smolagents**, **Model Context Protocol (FastMCP)**, **Google Agent-to-Agent (A2A)**, and a real-time **React + XYFlow Visual Cockpit**.

AgentSwarm demonstrates how to coordinate autonomous specialist agents across strict protocol boundaries to diagnose operational anomalies, search procedural knowledge playbooks, dispatch remediations, audit safety & compliance, and synthesize grounded resolutions.

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Runtime smolagents](https://img.shields.io/badge/agents-smolagents-yellow.svg)](https://github.com/huggingface/smolagents)
[![Tools FastMCP](https://img.shields.io/badge/tools-FastMCP_v1-green.svg)](https://modelcontextprotocol.io/)
[![Protocol Google A2A](https://img.shields.io/badge/protocol-Google_A2A-orange.svg)](https://github.com/google/a2a)
[![Frontend XYFlow + React](https://img.shields.io/badge/frontend-XYFlow_React-cyan.svg)](https://reactflow.dev/)
[![Inference Ollama](https://img.shields.io/badge/inference-Ollama_Local_&_Cloud-darkgreen.svg)](https://ollama.ai/)

---

## Architecture Overview

AgentSwarm enforces clean hexagonal decoupling using two open industry standards:
- **Google A2A (Agent-to-Agent)** for inter-agent delegation and autonomous collaboration over HTTP JSON-RPC 2.0.
- **Model Context Protocol (FastMCP)** for standardized tool execution, structured capabilities, and data access.

### System Topology & Protocol Decoupling

```mermaid
flowchart TD
    UI["AgentSwarm Visual Cockpit<br/><i>(React 19 + XYFlow :8006 / :5173)</i>"]
    
    subgraph Orchestration["Coordination Layer"]
        COORD["Coordinator Orchestrator<br/><i>(smolagents + Ollama LLM)</i>"]
    end

    subgraph Specialists["Specialist Agent Swarm (Google A2A Protocol)"]
        direction LR
        ANL["Analyst Agent<br/><b>Port :8101</b><br/><i>Telemetry & Anomaly Diagnosis</i>"]
        KNOW["Knowledge Agent<br/><b>Port :8102</b><br/><i>Policy & Playbook Retrieval</i>"]
        EXEC["Executor Agent<br/><b>Port :8103</b><br/><i>Action Execution & Mutation</i>"]
        REV["Reviewer Agent<br/><b>Port :8104</b><br/><i>Compliance & Security Audit</i>"]
        CUST["Custom Agent<br/><b>Port :8105</b><br/><i>Domain Blueprint Template</i>"]
    end

    subgraph Tooling["Model Context Protocol (FastMCP)"]
        MCP["AgentSwarm FastMCP Server<br/><i>(Port :8000 — Tool Execution Engine)</i>"]
    end

    subgraph Storage["Decoupled Storage & Adapters"]
        direction LR
        D_TEL[("System Telemetry &<br/>Metric Events (JSON)")]
        D_KNOW[("Playbooks & Policies<br/>(Markdown Knowledge)")]
        D_TASK[("Task Catalog &<br/>Execution Logs (JSON)")]
    end

    UI -->|REST / Run Directives| COORD
    COORD -->|A2A JSON-RPC :8101| ANL
    COORD -->|A2A JSON-RPC :8102| KNOW
    COORD -->|A2A JSON-RPC :8103| EXEC
    COORD -->|A2A JSON-RPC :8104| REV
    COORD -->|A2A JSON-RPC :8105| CUST

    ANL -->|FastMCP Tool Calls| MCP
    KNOW -->|FastMCP Tool Calls| MCP
    EXEC -->|FastMCP Tool Calls| MCP
    REV -->|FastMCP Tool Calls| MCP
    CUST -->|FastMCP Tool Calls| MCP

    MCP --> D_TEL
    MCP --> D_KNOW
    MCP --> D_TASK

    COORD -.->|Live SSE Event Stream| UI

    classDef ui fill:#1e293b,stroke:#38bdf8,stroke-width:2px,color:#f8fafc;
    classDef coord fill:#0f172a,stroke:#818cf8,stroke-width:2px,color:#f8fafc;
    classDef specialist fill:#1e293b,stroke:#34d399,stroke-width:1.5px,color:#f8fafc;
    classDef mcp fill:#1e293b,stroke:#f59e0b,stroke-width:2px,color:#f8fafc;
    classDef data fill:#0f172a,stroke:#94a3b8,stroke-width:1px,color:#cbd5e1;

    class UI ui;
    class COORD coord;
    class ANL,KNOW,EXEC,REV,CUST specialist;
    class MCP mcp;
    class D_TEL,D_KNOW,D_TASK data;
```

---

## Visual Multi-Agent Cockpit

AgentSwarm features a high-performance **React 19 + XYFlow Visual Cockpit** providing end-to-end observability into autonomous swarm orchestration, A2A protocol delegation, and FastMCP tool executions:

### 1. Operations Desk & Swarm Topology Canvas
The visual cockpit opens to a real-time topology map connecting the Coordinator, Specialist Agents, FastMCP Server, and persistent storage layers. The left **Operations Desk** offers 5 verified incident quick-presets alongside an interactive directive prompt and model selector.

![AgentSwarm Initial Cockpit](assets/agentswarm_cockpit_initial.png)

- **Swarm Topology:** Interactive XYFlow canvas displaying protocol boundaries (`Google A2A`, `FastMCP`, and data adapters).
- **Operations Desk:** Instant selection of common operational scenarios (Incident Triage, Compliance Audit, Telemetry Anomaly, Rollout Verification, and Universal Directives).
- **Inference Control:** Dynamic model switching across local Ollama instances (`qwen3.5:9b`) and cloud endpoints (`gpt-oss:120b-cloud`).

### 2. Live Swarm Pipeline Execution & Grounded Resolution
Triggering a scenario dispatches parallel and sequential delegations across the specialist swarm. Live execution latencies, protocol edge activity, and SSE trace events stream in real time.

![AgentSwarm Scenario Completed](assets/agentswarm_scenario_completed.png)

- **Live Status & Latency:** Real-time visual feedback with per-agent latency pills (e.g. Analyst `4652ms`, Knowledge `3021ms`, Executor `2948ms`).
- **Realtime Execution Trace:** Detailed bottom drawer logging every protocol message (`user`, `a2a`, `mcp`) with millisecond timestamps and trace IDs.
- **Synthesized Resolution:** Live markdown synthesis grounded by reports from all 4 specialists.

### 3. Specialist Component Inspector (Telemetry & Diagnostic Payloads)
Clicking any agent card or topology node opens the **Component Inspector**, showing its protocol bindings, dedicated port, registered FastMCP tools, and live output payloads.

![AgentSwarm Analyst Inspector](assets/agentswarm_analyst_inspected.png)

- **Protocol Metadata:** Displays port (`:8101`), transport (`Google A2A JSON-RPC 2.0`), and capability declarations.
- **Payload Viewer:** Formatted structured JSON output with tabbed views for Overview summary cards and raw JSON objects.

### 4. Safety & Governance Audit Inspection
The Reviewer Specialist evaluates security policies, RBAC access controls, and operational blast radii before giving sign-off on remediation tasks.

![AgentSwarm Reviewer Inspector](assets/agentswarm_reviewer_inspected.png)

- **Audit Policy Verification:** Checks against `POL-RBAC-01`, `POL-DATA-02` (PII masking), and `POL-SAFE-03` (blast radius).
- **Risk Assessment:** Generates an official audit ticket (e.g. `AUD-9967C53F`) and classifies risk level (`LOW`, `DEGRADED`, or `CRITICAL`).

### 5. Full-Width Maximized Operational Report
For deep operational reviews and executive summaries, the resolution drawer features horizontal drag-resizing and one-click full-width maximization.

![AgentSwarm Maximized Resolution](assets/agentswarm_resolution_maximized.png)

- **Structured Operational Synthesis:** Clear breakdown including *Situation Overview*, *Actions Already Completed*, and *Next-Step Recommendations*.
- **Direct Export:** Includes one-click Markdown clipboard copy for immediate sharing in incident channels and ticket management systems.

---

## The Specialist Agent Roster

Each specialist in AgentSwarm is an independent autonomous service running its own `smolagents.ToolCallingAgent` exposed via a standard Google A2A Starlette server:

| Specialist Agent | Port | Primary Responsibility | FastMCP Tools Utilized |
|:-----------------|:----:|:-----------------------|:-----------------------|
| **Analyst Agent** | `:8101` | Evaluates system telemetry, latency distributions, and flags anomalies | `get_system_metrics`, `analyze_system_telemetry` |
| **Knowledge Agent** | `:8102` | RAG vector search across operational playbooks and governance policies | `search_knowledge_base`, `get_knowledge_document` |
| **Executor Agent** | `:8103` | Dispatches service mutations, rollbacks, scaling, and restarts | `execute_swarm_action` |
| **Reviewer Agent** | `:8104` | Audits security guardrails, PII masking, RBAC rules, and risk levels | `audit_compliance` |
| **Custom Agent** | `:8105` | Developer template/blueprint for rapid domain-specific specialization | Domain-specific tools |

---

## FastMCP Tool Engine

AgentSwarm hosts an MCP v1 server on port `:8000` exposing standardized tools to the swarm:

- `search_knowledge_base(query, limit)`: Ranked search across markdown playbooks.
- `get_knowledge_document(document_id)`: Full content retrieval of governing guidelines.
- `get_system_metrics(cluster_id)`: Service-level latency p99, error rates, CPU/memory telemetry.
- `analyze_system_telemetry(cluster_id)`: Deterministic anomaly diagnosis.
- `execute_swarm_action(action_type, target, parameters)`: Safe operational action execution.
- `audit_compliance(subject, context)`: Evaluates compliance, safety guardrails, and risk levels.
- `get_swarm_health()`: Swarm cluster health, version, and active service topology.
- `swarm://knowledge/{document_id}`: Resource URI for direct document read.

---

## Hexagonal Layer Decoupling

AgentSwarm enforces strict unidirectional dependencies verified by automated architecture tests:

```
[ Domain Entities ] (Pure Pydantic models - zero external framework dependencies)
        ▲
[ Ports Layer ]     (Abstract Repository and Dispatcher interfaces)
        ▲
[ Adapters Layer ]  (Concrete implementations: JSON, Markdown, Mock Dispatcher)
        ▲
[ Services Layer ]  (Business orchestration: Knowledge, Telemetry, Action, Audit)
        ▲
[ FastMCP Server ]  (Thin transport adapter mapping MCP tools to Services)
        ▲
[ Specialist Agents ] (smolagents calling FastMCP tools; exposed via Google A2A)
        ▲
[ Coordinator ]     (Dispatches via A2A; synthesizes final grounded answer)
        ▲
[ API & Cockpit ]   (FastAPI adapter, SSE event streaming, React XYFlow visualizer)
```

**Architecture Rules (enforced in CI via `test_architecture_rules.py`):**
1. Domain layer imports zero third-party frameworks (`fastapi`, `starlette`, `smolagents`, `mcp`, `a2a`).
2. Application services never import transport or agent frameworks.
3. The Coordinator communicates with specialists exclusively through the Google A2A protocol.
4. Specialist agents never import or directly invoke each other.

---

## Quickstart Guide

### Prerequisites
- Python 3.11+
- Node.js 18+ (for frontend cockpit)
- Ollama running locally (or Ollama Cloud API key configured)

### 1. Installation

```bash
# Clone the repository
git clone https://github.com/CagriCatik/AgentSwarm.git
cd AgentSwarm

# Run automated development installer
dev.bat install
```

Or manually:
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
cd frontend && npm install && cd ..
```

### 2. Launch Development Environment

```bash
# Start backend and frontend simultaneously
dev.bat full

# Or start only backend (:8006)
dev.bat backend

# Or start only frontend (:5173)
dev.bat frontend
```

- **Visual Cockpit:** [http://127.0.0.1:5173](http://127.0.0.1:5173)
- **FastAPI Backend:** [http://127.0.0.1:8006](http://127.0.0.1:8006)
- **Interactive Swagger Docs:** [http://127.0.0.1:8006/docs](http://127.0.0.1:8006/docs)
- **OpenAPI Schema:** [http://127.0.0.1:8006/openapi.json](http://127.0.0.1:8006/openapi.json)

### 3. Interactive Terminal CLI

Run the Rich-powered terminal chat interface:

```bash
python main.py --mode cli
```

CLI commands available:
- `/help`: Display operational commands.
- `/models`: View and switch between local and cloud Ollama models.
- `/tasks`: List sample benchmarks and tasks.
- `/playbooks`: View available knowledge base documents.
- `/metrics`: Inspect active service telemetry status.

### 4. Running Verification Test Suite

```bash
# Run complete test suite across all architectural layers
pytest tests/backend/unit tests/backend/contract tests/backend/integration tests/backend/e2e/
```

### 5. Docker Deployment

```bash
docker-compose up -d
```

---

## Extending the Swarm

### Adding a New Specialist Agent in 4 Steps

AgentSwarm includes a complete blueprint agent in `backend/agents/custom/`:

1. **Define Agent Card (`card.py`):** Declare the agent name, version, and capabilities.
2. **Implement Agent Runtime (`agent.py`):** Bind domain-relevant FastMCP tools and system prompt.
3. **Wrap in Executor (`executor.py`):** Provide A2A lifecycle handling (`execute()`, `cancel()`).
4. **Expose A2A Server (`server.py`):** Create the Starlette JSON-RPC 2.0 app and assign a port.

Register the agent in `config/config.yaml` and the Coordinator will automatically discover it via A2A!

---

## License

MIT License. Designed as a clean, modular reference architecture for autonomous multi-agent engineering.
