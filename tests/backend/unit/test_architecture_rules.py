"""AST-based architecture boundary tests enforcing strict layer decoupling in AgentSwarm."""

import ast
from pathlib import Path


def get_imports_from_file(file_path: Path) -> list[str]:
    """Parse python file and extract all imported module names."""
    tree = ast.parse(file_path.read_text(encoding="utf-8"))
    imports: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.append(alias.name)
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                imports.append(node.module)
    return imports


def test_domain_layer_has_no_framework_dependencies():
    """Domain must not import MCP, smolagents, A2A, or HTTP libraries."""
    forbidden = ["mcp", "smolagents", "a2a", "httpx", "starlette", "fastapi"]
    domain_dir = Path("backend/domain")
    for file in domain_dir.glob("*.py"):
        imports = get_imports_from_file(file)
        for imp in imports:
            for bad in forbidden:
                assert not imp.startswith(bad), (
                    f"Architecture violation: {file.name} imports '{imp}', which is forbidden in domain layer!"
                )


def test_application_layer_has_no_transport_or_agent_frameworks():
    """Application layer must not import MCP, smolagents, or A2A."""
    forbidden = ["mcp", "smolagents", "a2a", "starlette"]
    app_dir = Path("backend/application")
    for file in app_dir.glob("*.py"):
        imports = get_imports_from_file(file)
        for imp in imports:
            for bad in forbidden:
                assert not imp.startswith(bad), (
                    f"Architecture violation: {file.name} imports '{imp}', which is forbidden in application layer!"
                )


def test_coordinator_does_not_import_mcp_server_or_specialist_agents():
    """Coordinator must communicate ONLY via A2A, not by importing specialist classes or MCP."""
    forbidden = [
        "backend.mcp_server",
        "backend.agents.analyst.agent",
        "backend.agents.knowledge.agent",
        "backend.agents.executor.agent",
        "backend.agents.reviewer.agent",
        "backend.adapters",
    ]
    coord_dir = Path("backend/agents/coordinator")
    for file in coord_dir.glob("*.py"):
        imports = get_imports_from_file(file)
        for imp in imports:
            for bad in forbidden:
                assert not imp.startswith(bad), (
                    f"Architecture violation: {file.name} imports '{imp}' directly into Coordinator!"
                )


def test_specialist_agents_isolation():
    """Analyst Agent must not import Knowledge Agent, Executor must not import Reviewer, etc."""
    specialists = ["analyst", "knowledge", "executor", "reviewer", "custom"]
    for s in specialists:
        agent_dir = Path(f"backend/agents/{s}")
        if not agent_dir.exists():
            continue
        for file in agent_dir.glob("*.py"):
            imports = get_imports_from_file(file)
            for imp in imports:
                for other in specialists:
                    if other != s:
                        assert f"agents.{other}" not in imp, (
                            f"Architecture violation: {s} agent file {file.name} imports '{imp}' from {other}!"
                        )
