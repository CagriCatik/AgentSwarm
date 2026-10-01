"""Structured logging with trace ID support."""

import contextvars
import logging
import sys
import time
import uuid
from typing import Any, Optional

# Context variable for request trace ID
trace_id_ctx: contextvars.ContextVar[str] = contextvars.ContextVar("trace_id", default="")


def set_trace_id(tid: Optional[str] = None) -> str:
    """Set or generate a new trace_id in the current context."""
    val = tid or uuid.uuid4().hex[:8]
    trace_id_ctx.set(val)
    return val


def get_trace_id() -> str:
    """Get the current trace_id or generate one if missing."""
    tid = trace_id_ctx.get()
    if not tid:
        tid = set_trace_id()
    return tid


class TraceFormatter(logging.Formatter):
    """Log formatter that includes trace_id and structured metadata."""

    def format(self, record: logging.LogRecord) -> str:
        tid = trace_id_ctx.get() or getattr(record, "trace_id", "--------")
        record.trace_id = tid
        return super().format(record)


def setup_logging(level: int = logging.INFO) -> None:
    """Configure root logging with trace-enabled formatting."""
    handler = logging.StreamHandler(sys.stdout)
    formatter = TraceFormatter(
        fmt="%(asctime)s [%(levelname)s] [trace=%(trace_id)s] %(name)s: %(message)s",
        datefmt="%H:%M:%S",
    )
    handler.setFormatter(formatter)

    root = logging.getLogger()
    root.setLevel(level)
    # Avoid duplicate handlers on re-init
    root.handlers.clear()
    root.addHandler(handler)


def get_logger(name: str) -> logging.Logger:
    """Return a logger configured for the component."""
    return logging.getLogger(name)


class OperationTimer:
    """Context manager to measure operation durations and log outcomes."""

    def __init__(
        self,
        logger: logging.Logger,
        component: str,
        operation: str,
        extra: Optional[dict[str, Any]] = None,
    ):
        self.logger = logger
        self.component = component
        self.operation = operation
        self.extra = extra or {}
        self.start_time: float = 0.0

    def __enter__(self) -> "OperationTimer":
        self.start_time = time.perf_counter()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        duration_ms = round((time.perf_counter() - self.start_time) * 1000, 2)
        success = exc_type is None
        error_type = exc_type.__name__ if exc_type else None

        msg = (
            f"component={self.component} operation={self.operation} "
            f"duration_ms={duration_ms} success={success}"
        )
        if error_type:
            msg += f" error_type={error_type}"
        for k, v in self.extra.items():
            msg += f" {k}={v}"

        if success:
            self.logger.info(msg)
        else:
            self.logger.error(msg)
