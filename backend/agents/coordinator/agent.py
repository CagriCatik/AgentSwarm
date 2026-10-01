"""Coordinator Agent interface."""

from typing import Any, Optional
from backend.agents.coordinator.orchestrator import CoordinatorOrchestrator


class CoordinatorAgent:
    """Top-level coordinator agent delegating tasks strictly over A2A."""

    def __init__(self, orchestrator: Optional[CoordinatorOrchestrator] = None, model_name: Optional[str] = None):
        self.orchestrator = orchestrator or CoordinatorOrchestrator()
        if model_name:
            self.orchestrator.set_model(model_name)

    def set_model(self, model_name: str) -> None:
        """Update active Ollama model."""
        self.orchestrator.set_model(model_name)

    def handle_request(self, user_query: str, callback: Optional[Any] = None) -> str:
        """Handle incoming operational user inquiry."""
        return self.orchestrator.run(user_query, callback=callback)
