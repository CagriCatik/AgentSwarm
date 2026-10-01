"""Rich terminal interface for interactive AgentSwarm Multi-Agent Lab."""

import json
import time
from typing import Any, Optional
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich.markdown import Markdown
from rich.prompt import Prompt

from backend.common.config import get_config
from backend.common.logging import setup_logging, set_trace_id, get_logger
from backend.agents.coordinator.agent import CoordinatorAgent
from backend.agents.shared.model_factory import (
    list_available_ollama_models,
)

import sys

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

console = Console()
logger = get_logger("cli_chat")


def display_banner(active_model: str) -> None:
    """Print styled title panel and environment status."""
    cfg = get_config()
    header_text = Text()
    header_text.append("[AGENTSWARM] Production-Grade Multi-Agent Reference Architecture\n", style="bold cyan")
    header_text.append("smolagents", style="bold yellow")
    header_text.append("  |  ")
    header_text.append("FastMCP", style="bold magenta")
    header_text.append("  |  ")
    header_text.append("Google A2A Protocol", style="bold blue")
    header_text.append("  |  ")
    header_text.append("React XYFlow Cockpit\n\n", style="bold green")

    header_text.append("Active Model : ", style="bold white")
    header_text.append(f"{active_model}\n", style="bold cyan underline")
    header_text.append("MCP Server   : ", style="bold white")
    header_text.append(f"http://{cfg.mcp.host}:{cfg.mcp.port} (Tools & Knowledge Resources)\n", style="green")
    header_text.append("A2A Agents   : ", style="bold white")
    header_text.append(
        f"Analyst ({cfg.agents.analyst.port}) | Knowledge ({cfg.agents.knowledge.port}) | "
        f"Executor ({cfg.agents.executor.port}) | Reviewer ({cfg.agents.reviewer.port}) | Custom ({cfg.agents.custom.port})\n",
        style="green",
    )

    header_text.append("\nType ", style="dim")
    header_text.append("/help", style="bold yellow")
    header_text.append(" for commands, or ask any swarm inquiry directly.", style="dim")

    panel = Panel(header_text, border_style="cyan", expand=False)
    console.print(panel)


def display_help() -> None:
    """Show available slash commands in a styled table."""
    table = Table(title="Available Interactive Commands", border_style="blue", show_header=True)
    table.add_column("Command", style="bold yellow", width=22)
    table.add_column("Description", style="white")

    table.add_row("/models", "List local and cloud Ollama models with status and sizes")
    table.add_row("/model <name>", "Switch active Ollama model (e.g. /model gpt-oss:20b-cloud)")
    table.add_row("/tasks", "Display list of sample benchmark swarm tasks")
    table.add_row("/playbooks", "List available knowledge playbooks and standard policies")
    table.add_row("/metrics", "Display current telemetry status and evaluated services")
    table.add_row("/clear", "Clear the terminal screen")
    table.add_row("/help", "Display this help menu")
    table.add_row("/quit or exit", "Exit the interactive session")
    console.print(table)


def display_models(active_model: str) -> None:
    """Fetch and display available local & cloud models from Ollama."""
    with console.status("[bold cyan]Fetching Ollama models...[/bold cyan]", spinner="dots"):
        models = list_available_ollama_models()

    if not models:
        console.print("[red]Could not connect to Ollama or no models found on http://localhost:11434.[/red]")
        return

    table = Table(title="Available Ollama Models", border_style="cyan", show_header=True)
    table.add_column("Model Name", style="bold white")
    table.add_column("Type", style="magenta")
    table.add_column("Size", style="green")
    table.add_column("Active", style="yellow")

    for m in models:
        name = m["name"]
        is_active = "[bold green][ACTIVE][/bold green]" if name == active_model else ""
        table.add_row(name, m["type"], str(m["size"]), is_active)

    console.print(table)


def display_tasks() -> None:
    """Show benchmark tasks table."""
    path = Path(get_config().data.tasks)
    if not path.exists():
        console.print("[red]Tasks data file not found.[/red]")
        return

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    table = Table(title="Swarm Benchmark Tasks", border_style="green", show_header=True)
    table.add_column("Task ID", style="bold yellow")
    table.add_column("Title", style="white")
    table.add_column("Category", style="cyan")
    table.add_column("Priority", style="bold magenta")
    table.add_column("Target Service", style="blue")

    for t in data:
        table.add_row(
            t.get("task_id", ""),
            t.get("title", ""),
            t.get("category", "General"),
            t.get("priority", "NORMAL"),
            t.get("target_service", "N/A"),
        )

    console.print(table)


def display_playbooks() -> None:
    """Show available knowledge playbooks."""
    path = Path(get_config().data.knowledge)
    if not path.exists():
        console.print("[red]Knowledge directory not found.[/red]")
        return

    table = Table(title="AgentSwarm Knowledge Base Playbooks", border_style="yellow")
    table.add_column("Document ID", style="bold cyan")
    table.add_column("Title", style="bold white")
    table.add_column("Category", style="dim")

    for f in path.glob("*.md"):
        title = f.stem.replace("_", " ").title()
        category = "General"
        lines = f.read_text(encoding="utf-8").splitlines()
        for l in lines:
            if l.startswith("# "):
                title = l[2:].strip()
            elif l.lower().startswith("**category:**"):
                category = l.split(":", 1)[1].strip()
        table.add_row(f.stem, title, category)

    console.print(table)


def display_metrics() -> None:
    """Show telemetry status."""
    path = Path(get_config().data.metrics)
    if not path.exists():
        console.print("[red]Telemetry file not found.[/red]")
        return

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    table = Table(title="System Telemetry Snapshot", border_style="cyan")
    table.add_column("Service", style="bold white")
    table.add_column("Status", style="bold")
    table.add_column("CPU %", style="yellow")
    table.add_column("p99 Latency", style="magenta")
    table.add_column("Error Rate", style="red")

    for cluster in data.get("clusters", []):
        for s in cluster.get("services", []):
            st = s.get("status", "HEALTHY")
            st_color = "green" if st == "HEALTHY" else "bold red"
            table.add_row(
                s.get("service_name", ""),
                f"[{st_color}]{st}[/{st_color}]",
                f"{s.get('cpu_usage_pct', 0)}%",
                f"{s.get('p99_latency_ms', 0)}ms",
                f"{s.get('error_rate_pct', 0)}%",
            )

    console.print(table)


def create_cli_coordinator(active_model: Optional[str] = None) -> CoordinatorAgent:
    """Create CoordinatorAgent, seamlessly using in-process A2A apps if standalone servers are offline."""
    if not active_model:
        active_model = get_config().ollama.model
    import httpx
    from starlette.testclient import TestClient
    from backend.agents.analyst.server import create_analyst_a2a_app
    from backend.agents.knowledge.server import create_knowledge_a2a_app
    from backend.agents.executor.server import create_executor_a2a_app
    from backend.agents.reviewer.server import create_reviewer_a2a_app
    from backend.agents.custom.server import create_custom_a2a_app
    from backend.agents.analyst.agent import AnalystAgent
    from backend.agents.knowledge.agent import KnowledgeAgent
    from backend.agents.executor.agent import ExecutorAgent
    from backend.agents.reviewer.agent import ReviewerAgent
    from backend.agents.custom.agent import CustomAgent
    from backend.agents.shared.model_factory import create_ollama_model
    from backend.agents.coordinator.orchestrator import CoordinatorOrchestrator
    from backend.agents.coordinator.a2a_client import A2AClient
    import uuid

    servers_online = False
    try:
        with httpx.Client(timeout=0.3) as probe:
            res = probe.get("http://127.0.0.1:8101/health")
            if res.status_code == 200:
                servers_online = True
    except Exception:
        servers_online = False

    if servers_online:
        coordinator = CoordinatorAgent()
        coordinator.set_model(active_model)
        return coordinator

    llm = create_ollama_model(model_id=active_model)
    analyst_app = create_analyst_a2a_app(agent=AnalystAgent(model=llm))
    knowledge_app = create_knowledge_a2a_app(agent=KnowledgeAgent(model=llm))
    executor_app = create_executor_a2a_app(agent=ExecutorAgent(model=llm))
    reviewer_app = create_reviewer_a2a_app(agent=ReviewerAgent(model=llm))
    custom_app = create_custom_a2a_app(agent=CustomAgent(model=llm))

    analyst_client = TestClient(analyst_app)
    knowledge_client = TestClient(knowledge_app)
    executor_client = TestClient(executor_app)
    reviewer_client = TestClient(reviewer_app)
    custom_client = TestClient(custom_app)

    a2a_client = A2AClient()

    def in_proc_send(base_url: str, text: str) -> dict[str, Any]:
        payload = {
            "jsonrpc": "2.0",
            "method": "execute",
            "params": {"task_input": text},
            "id": f"msg-{uuid.uuid4().hex[:8]}",
        }
        cfg = get_config()
        if str(cfg.agents.analyst.port) in base_url:
            res = analyst_client.post("/", json=payload)
        elif str(cfg.agents.knowledge.port) in base_url:
            res = knowledge_client.post("/", json=payload)
        elif str(cfg.agents.executor.port) in base_url:
            res = executor_client.post("/", json=payload)
        elif str(cfg.agents.reviewer.port) in base_url:
            res = reviewer_client.post("/", json=payload)
        elif str(cfg.agents.custom.port) in base_url:
            res = custom_client.post("/", json=payload)
        else:
            res = knowledge_client.post("/", json=payload)

        body = res.json()
        result_part = body.get("result", {})
        if isinstance(result_part, dict):
            return result_part
        return {"result": result_part}

    a2a_client.send_message = in_proc_send
    orchestrator = CoordinatorOrchestrator(a2a_client=a2a_client, model_name=active_model)
    return CoordinatorAgent(orchestrator=orchestrator)


def start_chat(
    query: Optional[str] = None,
    model: Optional[str] = None,
    default_model: Optional[str] = None,
) -> None:
    """Launch interactive Rich-powered CLI chat session or process single query."""
    setup_logging()
    chosen_model = model or default_model or get_config().ollama.model
    active_model = chosen_model
    coordinator = create_cli_coordinator(active_model)

    if query:
        display_banner(active_model)
        tid = set_trace_id()
        start_t = time.perf_counter()
        with console.status("[bold cyan]Orchestrating AgentSwarm...[/bold cyan]", spinner="dots") as spinner:
            def progress(msg: str):
                spinner.update(f"[bold cyan]{msg}[/bold cyan]")
            answer = coordinator.handle_request(query, callback=progress)

        duration = round((time.perf_counter() - start_t), 2)
        answer_panel = Panel(
            Markdown(answer),
            title=f"[bold green]Coordinator Response[/bold green] [dim]({active_model})[/dim]",
            subtitle=f"[dim]trace_id={tid} | latency={duration}s[/dim]",
            border_style="green",
            expand=True,
        )
        console.print(answer_panel)
        return

    display_banner(active_model)

    while True:
        try:
            user_input = Prompt.ask("\n[bold green]User[/bold green]").strip()
            if not user_input:
                continue

            # Command dispatch
            if user_input.lower() in ("exit", "quit", "q"):
                console.print("[bold cyan]Exiting AgentSwarm Lab. Goodbye![/bold cyan]")
                break
            elif user_input.lower() == "/help":
                display_help()
                continue
            elif user_input.lower() in ("/models", "/cloud"):
                display_models(active_model)
                continue
            elif user_input.lower().startswith("/model"):
                parts = user_input.split(maxsplit=1)
                if len(parts) > 1:
                    new_model = parts[1].strip()
                    active_model = new_model
                    coordinator = create_cli_coordinator(active_model)
                    console.print(f"[bold green]Switched active model to:[/bold green] [bold cyan]{active_model}[/bold cyan]")
                else:
                    display_models(active_model)
                continue
            elif user_input.lower() == "/tasks":
                display_tasks()
                continue
            elif user_input.lower() == "/playbooks":
                display_playbooks()
                continue
            elif user_input.lower() == "/metrics":
                display_metrics()
                continue
            elif user_input.lower() == "/clear":
                console.clear()
                display_banner(active_model)
                continue

            # Process operational question with live spinner
            tid = set_trace_id()
            start_t = time.perf_counter()

            with console.status("[bold cyan]Orchestrating AgentSwarm...[/bold cyan]", spinner="dots") as spinner:
                def progress(msg: str):
                    spinner.update(f"[bold cyan]{msg}[/bold cyan]")

                answer = coordinator.handle_request(user_input, callback=progress)

            duration = round((time.perf_counter() - start_t), 2)

            answer_panel = Panel(
                Markdown(answer),
                title=f"[bold green]Coordinator Response[/bold green] [dim]({active_model})[/dim]",
                subtitle=f"[dim]trace_id={tid} | latency={duration}s[/dim]",
                border_style="green",
                expand=True,
            )
            console.print(answer_panel)

        except (KeyboardInterrupt, EOFError):
            console.print("\n[bold cyan]Session closed. Goodbye![/bold cyan]")
            break
        except Exception as e:
            console.print(f"\n[bold red][Error][/bold red] {e}\n")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="AgentSwarm Multi-Agent Lab CLI")
    parser.add_argument("--query", "-q", type=str, default=None, help="Direct query to run without interactive REPL")
    parser.add_argument("--model", "-m", type=str, default=None, help="Model override (e.g. gpt-oss:20b-cloud)")
    args = parser.parse_args()
    start_chat(query=args.query, model=args.model)
