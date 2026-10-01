"""A2A HTTP/JSON-RPC Server for Knowledge Specialist Agent."""

from typing import Optional
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import JSONResponse
from starlette.routing import Route

from backend.agents.knowledge.agent import KnowledgeAgent
from backend.common.config import get_config


def create_knowledge_a2a_app(agent: Optional[KnowledgeAgent] = None) -> Starlette:
    """Create Starlette application exposing Knowledge Agent via A2A."""
    active_agent = agent or KnowledgeAgent()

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

        if method in ("execute", "search", "process_task", "a2a_call", "recommend_procedure"):
            task_input = params.get("task_input") or params.get("query") or params.get("input") or str(params)
            result = active_agent.process_task(str(task_input))
            return JSONResponse({
                "jsonrpc": "2.0",
                "result": result.model_dump(),
                "id": req_id,
            })

        elif method == "SendMessage":
            message_obj = params.get("message", {})
            parts = message_obj.get("parts", [])
            text = parts[0].get("text", "") if parts else ""
            result = active_agent.process_task(text)
            return JSONResponse({
                "jsonrpc": "2.0",
                "result": {
                    "message": {
                        "role": "ROLE_AGENT",
                        "parts": [{"text": result.model_dump_json()}],
                    }
                },
                "id": req_id,
            })

        elif method == "get_agent_card":
            return JSONResponse({
                "jsonrpc": "2.0",
                "result": {
                    "name": "Knowledge Agent",
                    "role": "Operational Playbooks & Guidelines",
                    "protocol": "Google A2A",
                    "skills": ["search_knowledge_base", "get_knowledge_document"],
                },
                "id": req_id,
            })

        return JSONResponse(
            {"jsonrpc": "2.0", "error": {"code": -32601, "message": f"Method '{method}' not found"}, "id": req_id},
            status_code=404,
        )

    async def handle_health(_request: Request) -> JSONResponse:
        return JSONResponse({"status": "HEALTHY", "agent": "knowledge"})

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
    uvicorn.run(create_knowledge_a2a_app(), host=cfg.agents.knowledge.host, port=cfg.agents.knowledge.port)
