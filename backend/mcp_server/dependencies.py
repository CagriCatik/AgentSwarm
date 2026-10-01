"""Dependency container for AgentSwarm MCP Server."""

from typing import Optional
from backend.common.config import get_config
from backend.adapters.markdown_knowledge_repository import MarkdownKnowledgeRepository
from backend.adapters.json_telemetry_repository import JsonTelemetryRepository
from backend.adapters.json_task_repository import JsonTaskRepository
from backend.adapters.mock_action_dispatcher import MockActionDispatcher
from backend.application.knowledge_service import KnowledgeService
from backend.application.telemetry_service import TelemetryService
from backend.application.action_service import ActionService
from backend.application.audit_service import AuditService


class ServiceContainer:
    """Singleton-style holder for initialized application services."""

    def __init__(
        self,
        knowledge_service: Optional[KnowledgeService] = None,
        telemetry_service: Optional[TelemetryService] = None,
        action_service: Optional[ActionService] = None,
        audit_service: Optional[AuditService] = None,
    ):
        config = get_config()
        knowledge_repo = MarkdownKnowledgeRepository(config.data.knowledge)
        telemetry_repo = JsonTelemetryRepository(
            metrics_file=config.data.metrics,
            events_file=config.data.events,
        )
        action_dispatcher = MockActionDispatcher()

        self.knowledge_service = knowledge_service or KnowledgeService(knowledge_repo)
        self.telemetry_service = telemetry_service or TelemetryService(telemetry_repo)
        self.action_service = action_service or ActionService(action_dispatcher)
        self.audit_service = audit_service or AuditService()


_container: Optional[ServiceContainer] = None


def get_container() -> ServiceContainer:
    """Retrieve global service container instance."""
    global _container
    if _container is None:
        _container = ServiceContainer()
    return _container


def set_container(container: ServiceContainer) -> None:
    """Override service container for tests or custom wiring."""
    global _container
    _container = container
