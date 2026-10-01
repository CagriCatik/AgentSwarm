# 07 - Testing Strategy

**AgentSwarm** contains an exhaustive test suite covering all architectural layers:

1. **Unit Tests** (`tests/backend/unit/`):
   - Configuration loading, structured logging with trace IDs, exception hierarchy.
   - Domain validation and entity constraints (Task, Knowledge, Telemetry, Action, Audit).
   - Repository adapters (JSON & Markdown) handling nominal, missing, and malformed inputs.
   - Application service business logic (TelemetryService, KnowledgeService, ActionService, AuditService).
   - AST-based architecture import linter enforcing layer decoupling (`test_architecture_rules.py`).

2. **Contract Tests** (`tests/backend/contract/`):
   - MCP Server discovery, schemas, tools, resources, error handling.
   - A2A Agent Cards, discovery endpoints, request execution, and cancellation across all specialist ports.
   - FastAPI REST endpoints, OpenAPI schemas, and SSE streaming event contracts.

3. **Integration Tests** (`tests/backend/integration/`):
   - Specialist agents tool isolation and output parsing.
   - Failure injection (offline agents, timeouts, corrupt JSON).
   - Live Ollama model invocation and structured synthesis.

4. **End-to-End Tests** (`tests/backend/e2e/`):
   - Realistic operational scenarios (Incident triage, compliance audits, cluster telemetry).
   - Live in-process A2A Starlette app execution with Coordinator synthesis.
   - Zero-emoji deterministic fallback verification.

Run all tests:
```powershell
pytest tests/backend/unit tests/backend/contract tests/backend/integration tests/backend/e2e/
```
