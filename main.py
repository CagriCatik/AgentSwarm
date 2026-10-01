"""Central entry point for AgentSwarm Multi-Agent Architecture & Reference Lab."""

import argparse
from pathlib import Path
import sys
from typing import Optional
import uvicorn

# Ensure project root and backend directory are in sys.path.
PROJECT_ROOT = Path(__file__).resolve().parent
BACKEND_DIR = PROJECT_ROOT / "backend"
for p in (str(PROJECT_ROOT), str(BACKEND_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

try:
    from common.config import get_config
    from common.logging import setup_logging, set_trace_id
except ImportError:
    from backend.common.config import get_config
    from backend.common.logging import setup_logging, set_trace_id


def run_mcp_server(port: Optional[int] = None, host: Optional[str] = None):
    """Start standalone AgentSwarm FastMCP server."""
    try:
        from mcp_server.server import create_mcp_server
    except ImportError:
        from backend.mcp_server.server import create_mcp_server

    cfg = get_config()
    active_host = host or cfg.mcp.host
    active_port = port or cfg.mcp.port
    print(f"Starting AgentSwarm FastMCP Server on http://{active_host}:{active_port}...")
    server = create_mcp_server()
    server.settings.host = active_host
    server.settings.port = active_port
    server.run(transport="sse")


def run_analyst_server(port: Optional[int] = None, host: Optional[str] = None):
    """Start standalone A2A Analyst Agent server."""
    try:
        from agents.analyst.server import create_analyst_a2a_app
    except ImportError:
        from backend.agents.analyst.server import create_analyst_a2a_app

    cfg = get_config()
    active_host = host or cfg.agents.analyst.host
    active_port = port or cfg.agents.analyst.port
    print(f"Starting Analyst A2A Server on http://{active_host}:{active_port}...")
    uvicorn.run(create_analyst_a2a_app(), host=active_host, port=active_port)


def run_knowledge_server(port: Optional[int] = None, host: Optional[str] = None):
    """Start standalone A2A Knowledge Agent server."""
    try:
        from agents.knowledge.server import create_knowledge_a2a_app
    except ImportError:
        from backend.agents.knowledge.server import create_knowledge_a2a_app

    cfg = get_config()
    active_host = host or cfg.agents.knowledge.host
    active_port = port or cfg.agents.knowledge.port
    print(f"Starting Knowledge A2A Server on http://{active_host}:{active_port}...")
    uvicorn.run(create_knowledge_a2a_app(), host=active_host, port=active_port)


def run_executor_server(port: Optional[int] = None, host: Optional[str] = None):
    """Start standalone A2A Executor Agent server."""
    try:
        from agents.executor.server import create_executor_a2a_app
    except ImportError:
        from backend.agents.executor.server import create_executor_a2a_app

    cfg = get_config()
    active_host = host or cfg.agents.executor.host
    active_port = port or cfg.agents.executor.port
    print(f"Starting Executor A2A Server on http://{active_host}:{active_port}...")
    uvicorn.run(create_executor_a2a_app(), host=active_host, port=active_port)


def run_reviewer_server(port: Optional[int] = None, host: Optional[str] = None):
    """Start standalone A2A Reviewer Agent server."""
    try:
        from agents.reviewer.server import create_reviewer_a2a_app
    except ImportError:
        from backend.agents.reviewer.server import create_reviewer_a2a_app

    cfg = get_config()
    active_host = host or cfg.agents.reviewer.host
    active_port = port or cfg.agents.reviewer.port
    print(f"Starting Reviewer A2A Server on http://{active_host}:{active_port}...")
    uvicorn.run(create_reviewer_a2a_app(), host=active_host, port=active_port)


def run_custom_server(port: Optional[int] = None, host: Optional[str] = None):
    """Start standalone A2A Custom Agent server (developer blueprint template)."""
    try:
        from agents.custom.server import create_custom_a2a_app
    except ImportError:
        from backend.agents.custom.server import create_custom_a2a_app

    cfg = get_config()
    active_host = host or cfg.agents.custom.host
    active_port = port or cfg.agents.custom.port
    print(f"Starting Custom A2A Server on http://{active_host}:{active_port}...")
    uvicorn.run(create_custom_a2a_app(), host=active_host, port=active_port)


def run_cockpit(port: Optional[int] = None, host: Optional[str] = None):
    """Start AgentSwarm Visual Multi-Agent Cockpit on FastAPI."""
    try:
        from api.app import create_api_app
    except ImportError:
        from backend.api.app import create_api_app

    cfg = get_config()
    active_port = port or cfg.cockpit.port
    active_host = host or cfg.cockpit.host

    print(f"Launching AgentSwarm Visual Cockpit on http://{active_host}:{active_port}...")
    try:
        uvicorn.run(create_api_app(), host=active_host, port=active_port)
    except OSError as e:
        if getattr(e, "winerror", None) == 10048 or "address already in use" in str(e).lower():
            print(f"\n[ERROR] Port {active_port} is already in use by another running instance of AgentSwarm.")
            print(f"To launch on a different port, pass: python main.py --port {active_port + 1}")
            sys.exit(1)
        raise


def main():
    parser = argparse.ArgumentParser(description="AgentSwarm: Multi-Agent Reference Architecture & Template")
    parser.add_argument(
        "--mode",
        choices=[
            "cockpit",
            "flow",
            "chat",
            "mcp-server",
            "analyst-server",
            "knowledge-server",
            "executor-server",
            "reviewer-server",
            "custom-server",
        ],
        default="cockpit",
        help="Execution mode (cockpit: XYFlow Visual Cockpit, chat: Rich CLI)",
    )
    parser.add_argument(
        "--query",
        type=str,
        default=None,
        help="Single query to execute in non-interactive batch mode",
    )
    parser.add_argument(
        "--model",
        type=str,
        default=None,
        help="LLM Model name (e.g. qwen3.5:9b, gpt-oss:20b-cloud)",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=None,
        help="Custom port for cockpit or servers (overrides config.yaml)",
    )
    parser.add_argument(
        "--host",
        type=str,
        default=None,
        help="Custom host to bind to (default: from config.yaml)",
    )

    args = parser.parse_args()

    # Prioritize single query batch execution if provided
    if args.query:
        setup_logging()
        set_trace_id()
        try:
            from cli.chat import create_cli_coordinator
        except ImportError:
            from backend.cli.chat import create_cli_coordinator
        coordinator = create_cli_coordinator(args.model)
        answer = coordinator.handle_request(args.query)
        print("\nAgentSwarm Resolution:\n" + "=" * 50)
        print(answer)
        return

    if args.mode in ("cockpit", "flow"):
        run_cockpit(port=args.port, host=args.host)
    elif args.mode == "chat":
        setup_logging()
        try:
            from cli.chat import start_chat
        except ImportError:
            from backend.cli.chat import start_chat
        start_chat(model=args.model)
    elif args.mode == "mcp-server":
        run_mcp_server(port=args.port, host=args.host)
    elif args.mode == "analyst-server":
        run_analyst_server(port=args.port, host=args.host)
    elif args.mode == "knowledge-server":
        run_knowledge_server(port=args.port, host=args.host)
    elif args.mode == "executor-server":
        run_executor_server(port=args.port, host=args.host)
    elif args.mode == "reviewer-server":
        run_reviewer_server(port=args.port, host=args.host)
    elif args.mode == "custom-server":
        run_custom_server(port=args.port, host=args.host)


if __name__ == "__main__":
    main()
