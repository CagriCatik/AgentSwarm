"""Factory for smolagents-compatible Ollama models supporting both local and cloud models."""

from typing import Any, Optional
import httpx
from smolagents import OpenAIServerModel
import backend.agents.shared.smolagents_patch  # noqa: F401
from backend.common.config import OllamaSettings, get_config
from backend.common.logging import get_logger

logger = get_logger("model_factory")


def list_available_ollama_models(base_url: Optional[str] = None) -> list[dict[str, Any]]:
    """Retrieve all models registered in the local Ollama instance (both local and cloud)."""
    url = (base_url or get_config().ollama.base_url).rstrip("/")
    tags_endpoint = f"{url}/api/tags"
    try:
        with httpx.Client(timeout=4.0) as client:
            res = client.get(tags_endpoint)
            if res.status_code == 200:
                models = res.json().get("models", [])
                results = []
                for m in models:
                    name = m.get("name", "")
                    size = m.get("size", 0)
                    is_cloud = "cloud" in name.lower() or bool(m.get("remote_model")) or size == 0
                    size_label = f"{round(size / (1024 * 1024), 1)} MB" if size > 0 else "Cloud / Hosted"
                    results.append({
                        "name": name,
                        "type": "Cloud Model" if is_cloud else "Local Model",
                        "size": size_label,
                        "modified": m.get("modified_at", "")[:10],
                    })
                return results
    except Exception as e:
        logger.warning(f"Could not list Ollama models from {tags_endpoint}: {e}")
    return []


def check_model_connectivity(model_id: str, base_url: Optional[str] = None) -> dict[str, Any]:
    """Test pinging an Ollama model to verify whether it is ready, needs credits, or retired."""
    url = (base_url or get_config().ollama.base_url).rstrip("/")
    chat_endpoint = f"{url}/api/chat"
    payload = {
        "model": model_id,
        "messages": [{"role": "user", "content": "ping"}],
        "stream": False,
    }
    try:
        with httpx.Client(timeout=8.0) as client:
            res = client.post(chat_endpoint, json=payload)
            if res.status_code == 200:
                return {"status": "READY", "code": 200, "message": "Model responded successfully."}
            elif res.status_code == 402:
                return {"status": "NEEDS_CREDITS", "code": 402, "message": "Model requires Ollama subscription/credits."}
            elif res.status_code == 410:
                return {"status": "RETIRED", "code": 410, "message": "Model has been retired."}
            else:
                return {"status": "ERROR", "code": res.status_code, "message": res.text[:100]}
    except httpx.TimeoutException:
        return {"status": "TIMEOUT", "code": 408, "message": "Request timed out."}
    except Exception as e:
        return {"status": "UNAVAILABLE", "code": 503, "message": str(e)}


def create_ollama_model(
    settings: Optional[OllamaSettings] = None,
    model_id: Optional[str] = None,
) -> OpenAIServerModel:
    """Create a smolagents-compatible model pointing to local Ollama.

    Args:
        settings: Optional Ollama configuration settings.
        model_id: Optional model name override (e.g. 'gpt-oss:20b-cloud', 'qwen3.5:9b', 'mistral:latest').
    """
    st = settings or get_config().ollama
    active_model = model_id or st.model
    api_base = f"{st.base_url.rstrip('/')}/v1"

    return OpenAIServerModel(
        model_id=active_model,
        api_base=api_base,
        api_key="ollama",
    )
