"""Shared screenshot artifact paths for frontend verification scripts."""

from __future__ import annotations

import os
from datetime import datetime
from pathlib import Path


DEFAULT_SCREENSHOTS_DIR = Path("test-artifacts/screenshots")
_RUN_DIR: Path | None = None


def screenshots_dir() -> Path:
    """Return this process' screenshot directory, creating it on first use."""
    global _RUN_DIR
    if _RUN_DIR is None:
        base_dir = Path(os.getenv("AGENTSWARM_SCREENSHOTS_DIR", DEFAULT_SCREENSHOTS_DIR))
        _RUN_DIR = base_dir / datetime.now().strftime("%Y%m%d-%H%M%S")
        _RUN_DIR.mkdir(parents=True, exist_ok=True)
        print(f"[UI-TEST] Screenshots will be saved to {_RUN_DIR.resolve()}")
    return _RUN_DIR


def screenshot_path(filename: str) -> str:
    """Return a string path suitable for Playwright screenshot(path=...)."""
    return str(screenshots_dir() / filename)
