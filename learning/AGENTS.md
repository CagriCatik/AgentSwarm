# Learning track instructions

- Preserve the existing AgentSwarm app outside `learning/`.
- Deliver incremental, executable lessons; mark unfinished lesson specs Planned.
- Use Python 3.11+ standard library where possible; justify and isolate each new dependency.
- Keep domain/application logic independent of smolagents, MCP, A2A, HTTP, React and storage adapters.
- No real system mutation or real customer/payment data. Use synthetic fixtures; deny side effects by default.
- Begin with deterministic tests. Add an opt-in live model or protocol test only where needed.
- Never claim unexecuted tests passed or invent latency, token usage, tool calls or protocol traffic.
- All tool actions must be bounded and validated; human approval must precede sensitive actions.
- Use versioned, official references for SDK APIs; pin verified dependency versions for each implemented integration.
- Keep CLI and UI orchestration shared. The UI observes real events; it must not fabricate execution.
- Add a chapter's actual code, README, exercises, expected output and failure tests before changing its roadmap status.
