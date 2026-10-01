"""Port interface for Action Dispatcher."""

from abc import ABC, abstractmethod
from backend.domain.action import ActionRequest, ActionResult


class ActionDispatcher(ABC):
    """Abstract port for executing operational actions across target systems."""

    @abstractmethod
    def dispatch(self, request: ActionRequest) -> ActionResult:
        """Execute the specified action and return structured result."""
        pass
