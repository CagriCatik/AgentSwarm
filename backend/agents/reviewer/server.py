"""Google A2A Server for Reviewer Specialist Agent."""

from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import JSONResponse
from starlette.routing import Route

from backend.agents.reviewer.agent import ReviewerAgent
from backend.common.config import get_config


def create_reviewer_a2a_app(agent: ReviewerAgent | None = None) -> Starlette:
    """Create Starlette app exposing Google A2A protocol endpoint for Reviewer Agent."""
    active_agent = agent or ReviewerAgent()

    async def handle_a2a_request(request: Request) -> JSONResponse:
        try:
            body = await request.json()
        except Exception:
            return JSONResponse(
                {"jsonrpc": "2.0", "error": {"code": -32700, "message": "Parse error"}, "id": None},
                status_code=400,
            )

        req_id = body.get("id", 1)
        method = body.get("method", "")
        params = body.get("params", {})

        if method in ("execute", "audit", "a2a_call", "process_task"):
            task_input = params.get("task_input") or params.get("subject") or params.get("input") or str(params)
            result = active_agent.process_task(str(task_input))
            return JSONResponse({
                "jsonrpc": "2.0",
                "result": result.model_dump(),
                "id": req_id,
            })

        elif method == "get_agent_card":
            return JSONResponse({
                "jsonrpc": "2.0",
                "result": {
                    "name": "Reviewer Agent",
                    "role": "Quality Control & Compliance Audit",
                    "protocol": "Google A2A",
                    "skills": ["audit_compliance"],
                },
                "id": req_id,
            })

        return JSONResponse(
            {"jsonrpc": "2.0", "error": {"code": -32601, "message": f"Method '{method}' not found"}, "id": req_id},
            status_code=404,
        )

    async def handle_health(_request: Request) -> JSONResponse:
        return JSONResponse({"status": "HEALTHY", "agent": "reviewer"})

    return Starlette(
        routes=[
            Route("/", handle_a2a_request, methods=["POST"]),
            Route("/a2a", handle_a2a_request, methods=["POST"]),
            Route("/health", handle_health, methods=["GET"]),
        ]
    )


if __name__ == "__main__":
    import uvicorn
    cfg = get_config()
    uvicorn.run(create_reviewer_a2a_app(), host=cfg.agents.reviewer.host, port=cfg.agents.reviewer.port)
