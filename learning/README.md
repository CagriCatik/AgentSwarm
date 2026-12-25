# Agentic AI Brick by Brick

A hands-on learning track inside AgentSwarm: learn agentic engineering patterns before adding distributed agent infrastructure.

The existing application remains the advanced integration reference. The labs here are independent: they must not import `backend`, require the cockpit, start an agent swarm, or require paid services by default.

## Start here

1. Read [ROADMAP.md](ROADMAP.md) and [ARCHITECTURE.md](ARCHITECTURE.md).
2. Complete [Lesson 01](01-foundations/README.md).
3. Record completion in [PROGRESS.md](PROGRESS.md).
4. Continue in order; an outline marked **Planned** is a specification, not a finished implementation.

## Requirements

Lesson 01: Python 3.11+ only. No package installation, API key, model download, Docker, Node.js or network.

From the repository root:

```bash
python learning/01-foundations/run.py
python -m unittest discover -s learning/01-foundations -p "test_*.py" -v
```

With uv (optional): `uv run --no-project python learning/01-foundations/run.py`.

## Learning design

Every chapter uses a single synthetic operations incident: a checkout service shows elevated payment errors and latency. It is an educational example, not connected to a real service.

Each chapter must define the problem, architecture, minimal implementation, experiment, expected result, failure tests and official references. Begin with deterministic code, compare alternatives on the same fixtures, then add a model, tools, protocols and visualization only when the previous design exposes a real limitation.

| Technology | First used | Why |
|---|---:|---|
| Python standard library | 01 | Deterministic reference, contracts and tests |
| Ollama / OpenAI-compatible provider | 02 | Real model experiments, optional |
| Hugging Face smolagents | 04 | Bounded tool-calling agent |
| SQLite (stdlib) | 06, 09 | Small retrieval corpus / durable state |
| Official MCP Python SDK + FastMCP | 10 | Real tool protocol boundary |
| A2A SDK | 11 | Remote agent interoperability, not just function calls |
| FastAPI + SSE + React / XYFlow | 12 | Visualize emitted events, not invented protocol activity |

No LangChain, LangGraph, vector database, Redis, Kafka, Kubernetes or container orchestration is required for the initial track. Dependencies are scoped to the first lesson that needs them; version-lock each implemented integration once it is verified.

See [REFERENCE_REVIEW.md](REFERENCE_REVIEW.md) for the existing prototype's strengths and learning opportunities.
