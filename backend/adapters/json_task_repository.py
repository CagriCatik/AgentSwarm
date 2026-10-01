"""JSON file adapter for TaskRepository port."""

import json
from pathlib import Path
from typing import Optional
from backend.domain.task import SwarmTask
from backend.ports.task_repository import TaskRepository
from backend.common.exceptions import RepositoryUnavailable


class JsonTaskRepository(TaskRepository):
    """File-backed task repository querying and persisting tasks."""

    def __init__(self, tasks_file: Path | str = "data/tasks/sample_tasks.json"):
        self.tasks_file = Path(tasks_file)

    def list_tasks(self, limit: int = 50) -> list[SwarmTask]:
        if not self.tasks_file.exists():
            return []
        try:
            raw = json.loads(self.tasks_file.read_text(encoding="utf-8"))
            return [SwarmTask(**item) for item in raw][:limit]
        except Exception as e:
            raise RepositoryUnavailable(f"Failed to read tasks from {self.tasks_file}: {e}") from e

    def get_by_id(self, task_id: str) -> Optional[SwarmTask]:
        tasks = self.list_tasks()
        for t in tasks:
            if t.task_id.lower() == task_id.lower():
                return t
        return None

    def save(self, task: SwarmTask) -> None:
        tasks = self.list_tasks(limit=1000)
        updated = False
        for i, existing in enumerate(tasks):
            if existing.task_id == task.task_id:
                tasks[i] = task
                updated = True
                break
        if not updated:
            tasks.append(task)

        try:
            self.tasks_file.parent.mkdir(parents=True, exist_ok=True)
            self.tasks_file.write_text(
                json.dumps([t.model_dump() for t in tasks], indent=2),
                encoding="utf-8",
            )
        except Exception as e:
            raise RepositoryUnavailable(f"Failed to save task to {self.tasks_file}: {e}") from e
