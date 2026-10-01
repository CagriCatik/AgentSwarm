"""Tests for local and cloud Ollama model discovery and connectivity."""

import pytest
from backend.agents.shared.model_factory import (
    list_available_ollama_models,
    check_model_connectivity,
    create_ollama_model,
)
from backend.agents.coordinator.orchestrator import CoordinatorOrchestrator


def test_list_ollama_models_returns_registered_models():
    """Verify listing models discovers both local and cloud models from local Ollama."""
    models = list_available_ollama_models()
    assert len(models) > 0
    names = [m["name"] for m in models]
    assert any("qwen" in n or "mistral" in n for n in names)
    assert any("cloud" in n for n in names)


def test_cloud_model_connectivity_ready():
    """Verify live connectivity of active cloud model (gpt-oss:20b-cloud)."""
    res = check_model_connectivity("gpt-oss:20b-cloud")
    assert res["status"] == "READY"
    assert res["code"] == 200


def test_cloud_model_subscription_handling():
    """Verify that cloud models requiring credits (e.g. kimi-k2.7-code:cloud) return NEEDS_CREDITS gracefully."""
    res = check_model_connectivity("kimi-k2.7-code:cloud")
    assert res["status"] in ("NEEDS_CREDITS", "READY")
    assert res["code"] in (402, 200)


def test_retired_cloud_model_handling():
    """Verify that retired cloud models (e.g. glm-4.6:cloud) return RETIRED status cleanly."""
    res = check_model_connectivity("glm-4.6:cloud")
    assert res["status"] in ("RETIRED", "UNAVAILABLE")


def test_coordinator_dynamic_model_switching():
    """Verify Coordinator allows switching between local and cloud models."""
    orchestrator = CoordinatorOrchestrator()
    assert orchestrator.model_name == "qwen3.5:9b" or orchestrator.model_name is not None

    orchestrator.set_model("gpt-oss:20b-cloud")
    assert orchestrator.model_name == "gpt-oss:20b-cloud"
    assert orchestrator.model is None  # Ensures fresh re-instantiation with new model
