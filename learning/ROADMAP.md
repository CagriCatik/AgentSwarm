# Learning roadmap

## Goal

Implement, understand and experimentally compare all 15 patterns, then visualize one correctly instrumented end-to-end incident run. Start with a baseline, avoid premature agents, and distinguish inter-process protocols from in-process calls.

| Lesson | Topic | Patterns / concepts | Status |
|---|---|---|---|
| 01 | [Foundations](01-foundations/README.md) | Deterministic baseline, contracts, test oracle | Ready |
| 02 | Model calls and fixed workflows | Prompt Chaining, Routing | Planned |
| 03 | Parallel workflows | Parallelization, fan-out/fan-in | Planned |
| 04 | Single agent and tool use | Tool Use, ReAct | Planned |
| 05 | Planning and execution | Plan and Execute | Planned |
| 06 | Retrieval and memory | RAG, Memory | Planned |
| 07 | Evaluation and sampling | Evaluator-Optimizer, Reflection, Best of N | Planned |
| 08 | Safety and approval | Guardrails, Human-in-the-Loop | Planned |
| 09 | Reliable execution | Retry and Recovery, checkpoints, trace events | Planned |
| 10 | MCP | FastMCP, client/server, tool schemas, transport | Planned |
| 11 | Multi-agent and A2A | Orchestrator-Workers, Handoff, A2A | Planned |
| 12 | Visual cockpit | Event-driven React + XYFlow, observability | Planned |

## Acceptance and gates

- **G1 (01–03):** Fixture-backed workflows and routing work without a running model in CI. LLM workflows are optional integrations. Parallel execution retains explicit failure records and deterministic aggregation.
- **G2 (04–07):** One bounded agent can request permitted read-only tools. Every factual claim has an evidence reference. Compare the same golden cases against baseline. Reflection, candidate sampling and worker count must be judged by correctness, time and cost.
- **G3 (08–09):** Denied/unapproved writes have no side effects; unknown outcomes require reconciliation. Runs have a durable ID, ordered events, budgets, timeouts and resumable state.
- **G4 (10–11):** A real MCP client lists/calls tools over a specified transport and a real A2A client exchanges a supported version's messages/tasks. Independent failure tests exercise each protocol boundary. No fabricated protocol or latency claims.
- **G5 (12):** The cockpit replays and streams recorded run events, displays partial errors and differentiates measured, simulated and missing data.

## Definition of done per lesson

- A small executable lab and reproducible commands.
- Clear separation between deterministic logic and model/framework/transport adapters.
- Positive, negative, boundary and repeatability tests.
- A labeled synthetic dataset and objective expected result.
- Primary references, limitations and a short comparison with the previous lesson.
- Offline tests pass; live integration tests are recorded separately and require explicit opt-in.
