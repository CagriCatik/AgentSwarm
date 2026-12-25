# Architecture and dependency rules

## Structural objective

The core incident workflow must remain useful without any LLM or network. A model is an optional decision-maker, MCP is a tool transport, A2A is a remote agent transport, and the cockpit is an observer.

```mermaid
flowchart TD
    input[Incident / fixture] --> workflow[Application workflow]
    workflow --> core[Deterministic domain + evidence]
    workflow --> model[Optional model adapter]
    model --> policy[Tool policy / budget]
    policy --> tools[Read-only tools]
    tools --> core
    workflow --> checks[Deterministic evaluator]
    checks --> output[Evidence-backed result]
    workflow -.-> events[Run event sink]
    events -.-> cockpit[Optional API + cockpit]
```

At the distributed stage (only after the local tool and agent boundaries are verified):

```mermaid
flowchart LR
    cli[CLI / Cockpit] --> controller[Workflow controller]
    controller --> agent[Single agent]
    agent --> gateway[Policy / Tool gateway]
    gateway --> mcp[Real MCP client]
    mcp --> server[FastMCP server]
    server --> core[Deterministic services]
    controller -. Optional A2A .-> specialist[Independent remote agent]
    controller -. Actual events .-> stream[SSE / replay]
    stream --> cli
```

### Dependency direction

- Domain and deterministic policies depend on stdlib only. No smolagents, MCP, A2A, HTTP, UI or storage imports.
- The application layer coordinates domain logic and narrow interfaces. It must not depend on transport implementations.
- Adapters may depend on core contracts; core code may not depend on adapters.
- An MCP server exposes approved tools, not arbitrary shell or filesystem access.
- A2A is introduced only for independent remote agents. Local workers are ordinary functions or managed agents.
- Cockpit consumes typed run events; UI state does not determine authorization, truth or actual workflow outcomes.
- The same workflow controller must produce CLI and cockpit results; do not copy orchestration into UI/API runners.
- An LLM cannot grant itself access, approve its own mutation or decide whether a tool is authorized.

### Module map

Start small. Lesson 01 is standalone. As reuse becomes real, later lessons can extract a common narrow core inside `learning/`, with contracts such as:

| Boundary | Responsibilities |
|---|---|
| Domain | Input validation, severity rules, evidence and outcomes |
| Workflow | Explicit transitions, orchestration, bounded execution |
| Model port | Generate structured decisions; optional adapters implement the port |
| Tool port | Typed read-only calls, validated arguments, measured duration |
| Policy / approval | Rules outside LLM, deny by default for mutations |
| Retrieval port | Versioned documents and references |
| State and events | Run state, checkpoints, actual events, ordering |
| Transport adapters | MCP client/server, A2A client/server, HTTP streaming |
| UI | Render events, status, evidence, approval controls |

Do not create all modules prematurely. Extract responsibilities only when the current lesson requires a seam. Each function should do one named operation; no catch-all utility modules and no unrestricted dynamic dispatch.

### Test pressure

- malformed, missing, unknown, duplicated and contradictory inputs;
- exact threshold inclusivity and stable ordering;
- model unavailable, invalid tool decision, unauthorized operation;
- missing retrieval evidence and ambiguous result;
- worker timeout, partial failure, cancellation, resume and duplicate events;
- no side effect before approval, no retry of ambiguous mutation;
- actual protocol calls vs. local function calls, unsupported protocol versions;
- reconnect/replay ordering and honest timing metrics.

### Source of truth

Record structured run events at real execution boundaries, including run ID, sequence, timestamp, operation, status, optional actual measured duration and evidence references. A synthetic event must be labeled synthetic. Never present an estimated per-tool latency as measured.
