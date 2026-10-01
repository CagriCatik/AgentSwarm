"""Port interface for Swarm Task Repository."""

from abc import ABC, abstractmethod
from typing import Optional
from backend.domain.task import SwarmTask


class TaskRepository(ABC):
    """Abstract port for persisting and querying swarm tasks."""

    @abstractmethod
    def get_by_id(self, task_id: str) -> Optional[SwarmTask]:
        """Fetch a task by ID."""
        pass

    @abstractmethod
    def list_tasks(self, limit: int = 50) -> list[SwarmTask]:
        """List recorded swarm tasks."""
        pass

    @abstractmethod
    def save(self, task: SwarmTask) -> None:
        """Persist or update a task."""
        pass
