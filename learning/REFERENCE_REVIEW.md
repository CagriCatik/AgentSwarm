# Existing AgentSwarm reference: structural review

This is a focused static inspection of the existing main branch commit `a06afa1e73c2ed39c8bcd4470b69adab08cfa47a`, not a runtime audit or security certification. The application is preserved.

## Retain

- `backend/domain`, `backend/ports`, `backend/application`, `backend/adapters`: useful separation of deterministic services and infrastructure.
- Model factory, specialist boundaries, MCP tool definitions and A2A transport adapter: useful advanced examples.
- `frontend/`: existing React/XYFlow cockpit and inspector are valuable for the final integration lesson.
- Unit, contract, integration and E2E test directories: useful as examples and future regression targets.
- Synthetic data, markdown playbooks and mock action dispatcher: keep the learning track disconnected from production.

## Learn from the gaps

| Finding | Evidence | Learning requirement |
|---|---|---|
| Current default coordinator is a fixed sequence, not dynamic task decomposition | [orchestrator.py](../backend/agents/coordinator/orchestrator.py), `run()` calls analyst, knowledge, executor, reviewer sequentially | Compare fixed workflow, routing, a bounded single agent and dynamic orchestrator using the same incident fixtures. |
| In-process FastMCP calls do not demonstrate remote protocol transport | [mcp_factory.py](../backend/agents/shared/mcp_factory.py), binds directly to `server.call_tool()` | First teach a direct Python tool; then exercise actual MCP client/server stdio or Streamable HTTP with request/response contract tests. |
| Some MCP trace timing values are derived estimates | [runner.py](../backend/api/runner.py), multiplies measured agent duration by 0.5 for MCP events; some user/output times are constants | Instrument tool execution at the boundary, distinguish actual wire transport, local calls and synthetic events. Measure per-span wall time. |
| Review follows the executor | [orchestrator.py](../backend/agents/coordinator/orchestrator.py) and [runner.py](../backend/api/runner.py) | Keep actions mock-only; design a hard permission/approval gate before any future mutation. Reviewer output is not authorization. |
| The present search ranks lexical matches, not a vector index | [markdown_knowledge_repository.py](../backend/adapters/markdown_knowledge_repository.py), weighted title/tag/content terms | Teach lexical retrieval first; only add embeddings if measured recall/evidence improvements warrant it. |
| Run state/events are in memory | [execution_bus.py](../backend/api/execution_bus.py), in-memory records and listeners | Teach bounded queues, durable checkpointing, replay and concurrency contracts before production claims. |
| Frontend and CLI orchestration differ | [runner.py](../backend/api/runner.py) vs. [orchestrator.py](../backend/agents/coordinator/orchestrator.py) | One workflow controller, multiple observers/adapters. |
| Separate Python dependency manifests duplicate requirements | [pyproject.toml](../pyproject.toml), [requirements.txt](../requirements.txt) | Learn one dependency source of truth with optional per-stage groups and verified lockfiles, without altering the existing app now. |

No changes to the existing implementation are included in this initial learning track. The eventual capstone should be based on measured behavior and tested protocol boundaries rather than a blanket "production-grade" claim.

## Primary references

- [Anthropic — Building effective AI agents](https://www.anthropic.com/research/building-effective-agents)
- [OpenAI — Practical guide to building agents](https://openai.com/business/guides-and-resources/a-practical-guide-to-building-ai-agents/)
- [Hugging Face — smolagents agent reference](https://huggingface.co/docs/smolagents/en/reference/agents)
- [MCP specification — transports](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports)
- [Official MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)
- [A2A protocol](https://a2a-protocol.org/)
- [React Flow](https://reactflow.dev/learn)
- [OWASP Agentic Applications](https://genai.owasp.org/agentic-applications-2026/)

The current application pins MCP to the v1 series. For the new MCP lesson, choose and pin a supported SDK/protocol version in that lesson's environment. Do not mix v1 and v2 API examples or silently upgrade the existing application.
