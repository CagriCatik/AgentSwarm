"""In-memory Execution Event Bus and Run State Manager for real-time UI streaming."""

import asyncio
import datetime
import json
import uuid
from typing import Any, Optional
from backend.api.schemas import ExecutionEvent, RuntimeStatus


class RunRecord:
    """Stores full telemetry, event stream, and final answer for a single run."""

    def __init__(self, run_id: str, trace_id: str, message: str):
        self.run_id = run_id
        self.trace_id = trace_id
        self.message = message
        self.status: RuntimeStatus = "running"
        self.created_at = datetime.datetime.now(datetime.timezone.utc).isoformat()
        self.final_answer: Optional[str] = None
        self.error: Optional[str] = None
        self.duration_ms: Optional[float] = None
        self.events: list[ExecutionEvent] = []
        self._listeners: list[asyncio.Queue] = []
        self._sequence: int = 0

    def add_listener(self) -> asyncio.Queue:
        """Register a new SSE stream listener queue and replay past events."""
        q: asyncio.Queue = asyncio.Queue()
        # Replay history
        for ev in self.events:
            q.put_nowait(ev)
        self._listeners.append(q)
        return q

    def remove_listener(self, q: asyncio.Queue) -> None:
        if q in self._listeners:
            self._listeners.remove(q)

    def publish_event(
        self,
        event_name: str,
        component_id: Optional[str] = None,
        source: Optional[str] = None,
        target: Optional[str] = None,
        protocol: Optional[str] = None,
        operation: Optional[str] = None,
        duration_ms: Optional[float] = None,
        status: Optional[RuntimeStatus] = None,
        data: Optional[dict[str, Any]] = None,
        error: Optional[str] = None,
    ) -> ExecutionEvent:
        """Create, record, and dispatch an event to all live SSE listeners."""
        self._sequence += 1
        ev = ExecutionEvent(
            trace_id=self.trace_id,
            run_id=self.run_id,
            sequence=self._sequence,
            event=event_name,
            timestamp=datetime.datetime.now(datetime.timezone.utc).isoformat(),
            component_id=component_id,
            source=source,
            target=target,
            protocol=protocol,  # type: ignore
            operation=operation,
            duration_ms=duration_ms,
            status=status,
            data=data,
            error=error,
        )
        self.events.append(ev)
        for q in list(self._listeners):
            try:
                q.put_nowait(ev)
            except Exception:
                pass
        return ev


class ExecutionBus:
    """Thread-safe / async event bus managing runs and dispatching events."""

    def __init__(self):
        self._runs: dict[str, RunRecord] = {}

    def create_run(self, message: str, trace_id: Optional[str] = None) -> RunRecord:
        run_id = f"run-{uuid.uuid4().hex[:8]}"
        trace = trace_id or uuid.uuid4().hex[:8]
        record = RunRecord(run_id=run_id, trace_id=trace, message=message)
        self._runs[run_id] = record
        return record

    def get_run(self, run_id: str) -> Optional[RunRecord]:
        return self._runs.get(run_id)

    def list_runs(self) -> list[RunRecord]:
        return list(self._runs.values())


# Global singleton event bus
event_bus = ExecutionBus()
