"""FastAPI UI API Adapter for the AgentSwarm Visual Multi-Agent Cockpit."""

import asyncio
from typing import AsyncGenerator
from pathlib import Path
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from starlette.responses import StreamingResponse

from backend.common.config import get_config
from backend.api.schemas import (
    TopologyResponse,
    TopologyNode,
    TopologyEdge,
    CreateRunRequest,
    CreateRunResponse,
    RunStatusResponse,
)
from backend.api.execution_bus import event_bus, ExecutionEvent
from backend.api.runner import execute_run


def create_api_app() -> FastAPI:
    """Create and configure the FastAPI UI API adapter for AgentSwarm."""
    app = FastAPI(
        title="AgentSwarm Multi-Agent Cockpit API",
        description="FastAPI adapter providing swarm topology, run lifecycle, and SSE event streaming.",
        version="1.0.0",
    )

    # Enable CORS for local Vite dev server
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/api/health")
    async def get_health():
        config = get_config()
        return {
            "status": "ok",
            "system": "AgentSwarm",
            "active_model": config.ollama.model,
            "services": {
                "mcp": f"http://{config.mcp.host}:{config.mcp.port}",
                "analyst_a2a": config.agents.analyst.url,
                "knowledge_a2a": config.agents.knowledge.url,
                "executor_a2a": config.agents.executor.url,
                "reviewer_a2a": config.agents.reviewer.url,
                "custom_a2a": config.agents.custom.url,
            },
        }

    @app.get("/api/topology", response_model=TopologyResponse)
    async def get_topology() -> TopologyResponse:
        """Returns the formal multi-agent architecture topology for XYFlow."""
        config = get_config()
        nodes: list[TopologyNode] = [
            TopologyNode(
                id="user",
                kind="user",
                label="User Inquiry",
                description="User entrypoint and task inquiry",
            ),
            TopologyNode(
                id="coordinator",
                kind="coordinator",
                label="Coordinator",
                description=f"smolagents orchestrator ({config.ollama.model})",
                metadata={"model": config.ollama.model},
            ),
            TopologyNode(
                id="analyst-agent",
                kind="agent",
                label="Analyst Agent",
                description=f"Specialist A2A agent (Port {config.agents.analyst.port})",
                capabilities=["get_system_metrics", "analyze_system_telemetry"],
                tools=["get_system_metrics", "analyze_system_telemetry"],
                metadata={"url": config.agents.analyst.url, "protocol": "a2a"},
            ),
            TopologyNode(
                id="knowledge-agent",
                kind="agent",
                label="Knowledge Agent",
                description=f"Specialist A2A agent (Port {config.agents.knowledge.port})",
                capabilities=["search_knowledge_base", "get_knowledge_document"],
                tools=["search_knowledge_base", "get_knowledge_document"],
                metadata={"url": config.agents.knowledge.url, "protocol": "a2a"},
            ),
            TopologyNode(
                id="executor-agent",
                kind="agent",
                label="Executor Agent",
                description=f"Specialist A2A agent (Port {config.agents.executor.port})",
                capabilities=["execute_swarm_action"],
                tools=["execute_swarm_action"],
                metadata={"url": config.agents.executor.url, "protocol": "a2a"},
            ),
            TopologyNode(
                id="reviewer-agent",
                kind="agent",
                label="Reviewer Agent",
                description=f"Specialist A2A agent (Port {config.agents.reviewer.port})",
                capabilities=["audit_compliance"],
                tools=["audit_compliance"],
                metadata={"url": config.agents.reviewer.url, "protocol": "a2a"},
            ),
            TopologyNode(
                id="custom-agent",
                kind="agent",
                label="Custom Agent",
                description=f"Blueprint template agent (Port {config.agents.custom.port})",
                capabilities=["custom_action"],
                tools=["sample_custom_domain_tool"],
                metadata={"url": config.agents.custom.url, "protocol": "a2a"},
            ),
            TopologyNode(
                id="swarm-mcp",
                kind="mcp",
                label="AgentSwarm MCP Server",
                description=f"FastMCP Tool Server on Port {config.mcp.port}",
                tools=[
                    "get_system_metrics",
                    "analyze_system_telemetry",
                    "search_knowledge_base",
                    "get_knowledge_document",
                    "execute_swarm_action",
                    "audit_compliance",
                    "get_swarm_health",
                ],
                metadata={"url": f"http://{config.mcp.host}:{config.mcp.port}", "protocol": "mcp"},
            ),
            TopologyNode(
                id="data-knowledge",
                kind="data",
                label="Swarm Knowledge Base",
                description="Playbooks, guidelines, and compliance policies (Markdown)",
            ),
            TopologyNode(
                id="data-telemetry",
                kind="data",
                label="System Telemetry DB",
                description="Service metrics and operational event logs (JSON)",
            ),
            TopologyNode(
                id="output",
                kind="output",
                label="Synthesized Resolution",
                description="Grounded swarm synthesis & multi-agent resolution",
            ),
        ]

        edges: list[TopologyEdge] = [
            TopologyEdge(id="e-user-coord", source="user", target="coordinator", protocol="user", label="Query"),
            TopologyEdge(id="e-coord-analyst", source="coordinator", target="analyst-agent", protocol="a2a", label="A2A"),
            TopologyEdge(id="e-coord-knowledge", source="coordinator", target="knowledge-agent", protocol="a2a", label="A2A"),
            TopologyEdge(id="e-coord-executor", source="coordinator", target="executor-agent", protocol="a2a", label="A2A"),
            TopologyEdge(id="e-coord-reviewer", source="coordinator", target="reviewer-agent", protocol="a2a", label="A2A"),
            TopologyEdge(id="e-coord-custom", source="coordinator", target="custom-agent", protocol="a2a", label="A2A"),
            TopologyEdge(id="e-analyst-mcp", source="analyst-agent", target="swarm-mcp", protocol="mcp", label="MCP"),
            TopologyEdge(id="e-knowledge-mcp", source="knowledge-agent", target="swarm-mcp", protocol="mcp", label="MCP"),
            TopologyEdge(id="e-executor-mcp", source="executor-agent", target="swarm-mcp", protocol="mcp", label="MCP"),
            TopologyEdge(id="e-reviewer-mcp", source="reviewer-agent", target="swarm-mcp", protocol="mcp", label="MCP"),
            TopologyEdge(id="e-mcp-knowledgedata", source="swarm-mcp", target="data-knowledge", protocol="repository", label="Storage"),
            TopologyEdge(id="e-mcp-telemetrydata", source="swarm-mcp", target="data-telemetry", protocol="repository", label="Storage"),
            TopologyEdge(id="e-coord-output", source="coordinator", target="output", protocol="application", label="Synthesis"),
        ]

        return TopologyResponse(nodes=nodes, edges=edges)

    @app.post("/api/runs", response_model=CreateRunResponse)
    async def create_run(req: CreateRunRequest, background_tasks: BackgroundTasks) -> CreateRunResponse:
        """Initialize a new multi-agent pipeline run."""
        record = event_bus.create_run(message=req.message)
        asyncio.create_task(asyncio.to_thread(execute_run, record, req.model))
        return CreateRunResponse(
            run_id=record.run_id,
            trace_id=record.trace_id,
            status=record.status,
            created_at=record.created_at,
        )

    @app.get("/api/runs/{run_id}", response_model=RunStatusResponse)
    async def get_run_status(run_id: str) -> RunStatusResponse:
        """Fetch current run state and final answer if completed."""
        record = event_bus.get_run(run_id)
        if not record:
            raise HTTPException(status_code=404, detail="Run not found")
        return RunStatusResponse(
            run_id=record.run_id,
            trace_id=record.trace_id,
            status=record.status,
            message=record.message,
            final_answer=record.final_answer,
            error=record.error,
            duration_ms=record.duration_ms,
            events_count=len(record.events),
        )

    @app.get("/api/runs/{run_id}/events")
    async def stream_run_events(run_id: str):
        """Server-Sent Events (SSE) live event stream for a specific run."""
        record = event_bus.get_run(run_id)
        if not record:
            raise HTTPException(status_code=404, detail="Run not found")

        async def event_generator() -> AsyncGenerator[str, None]:
            q = record.add_listener()
            try:
                while True:
                    try:
                        ev: ExecutionEvent = await asyncio.wait_for(q.get(), timeout=1.0)
                        payload = ev.model_dump_json()
                        yield f"event: {ev.event}\ndata: {payload}\n\n"
                        if ev.event == "run_finished":
                            break
                    except asyncio.TimeoutError:
                        yield ": keepalive\n\n"
                        if record.status in ("success", "error") and q.empty():
                            break
            finally:
                record.remove_listener(q)

        return StreamingResponse(
            event_generator(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Accel-Buffering": "no",
            },
        )

    # Mount static frontend build if available
    dist_dir = Path(__file__).resolve().parents[2] / "frontend" / "dist"
    if not dist_dir.exists():
        dist_dir = Path("frontend/dist").resolve()
    if dist_dir.exists():
        app.mount("/", StaticFiles(directory=str(dist_dir), html=True), name="frontend")

    return app


api_app = create_api_app()
