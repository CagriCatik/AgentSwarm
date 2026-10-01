"""Configuration management using Pydantic and YAML for AgentSwarm."""

from pathlib import Path
from typing import Optional
import os
import yaml
from pydantic import BaseModel, Field


class OllamaSettings(BaseModel):
    base_url: str = Field(default="http://localhost:11434")
    model: str = Field(default="qwen3.5:9b")
    temperature: float = Field(default=0.1)


class McpSettings(BaseModel):
    host: str = Field(default="127.0.0.1")
    port: int = Field(default=8000)
    path: str = Field(default="/mcp")

    @property
    def url(self) -> str:
        return f"http://{self.host}:{self.port}{self.path}"


class AgentEndpointSettings(BaseModel):
    host: str = Field(default="127.0.0.1")
    port: int = Field(default=8101)

    @property
    def url(self) -> str:
        return f"http://{self.host}:{self.port}"


class AgentsSettings(BaseModel):
    analyst: AgentEndpointSettings = Field(default_factory=lambda: AgentEndpointSettings(port=8101))
    knowledge: AgentEndpointSettings = Field(default_factory=lambda: AgentEndpointSettings(port=8102))
    executor: AgentEndpointSettings = Field(default_factory=lambda: AgentEndpointSettings(port=8103))
    reviewer: AgentEndpointSettings = Field(default_factory=lambda: AgentEndpointSettings(port=8104))
    custom: AgentEndpointSettings = Field(default_factory=lambda: AgentEndpointSettings(port=8105))


class CockpitSettings(BaseModel):
    host: str = Field(default="127.0.0.1")
    port: int = Field(default=8006)

    @property
    def url(self) -> str:
        return f"http://{self.host}:{self.port}"


class CoordinatorSettings(BaseModel):
    max_delegations: int = Field(default=6)
    default_timeout_seconds: int = Field(default=30)


class DataSettings(BaseModel):
    knowledge: str = Field(default="data/knowledge")
    metrics: str = Field(default="data/telemetry/system_metrics.json")
    events: str = Field(default="data/telemetry/service_events.json")
    tasks: str = Field(default="data/tasks/sample_tasks.json")


class PromptsSettings(BaseModel):
    analyst_agent: str = Field(default="")
    knowledge_agent: str = Field(default="")
    executor_agent: str = Field(default="")
    reviewer_agent: str = Field(default="")
    custom_agent: str = Field(default="")
    coordinator_system: str = Field(default="")
    coordinator_synthesis_template: str = Field(default="")


class AppConfig(BaseModel):
    ollama: OllamaSettings = Field(default_factory=OllamaSettings)
    mcp: McpSettings = Field(default_factory=McpSettings)
    cockpit: CockpitSettings = Field(default_factory=CockpitSettings)
    agents: AgentsSettings = Field(default_factory=AgentsSettings)
    coordinator: CoordinatorSettings = Field(default_factory=CoordinatorSettings)
    data: DataSettings = Field(default_factory=DataSettings)
    prompts: PromptsSettings = Field(default_factory=PromptsSettings)


_config_instance: Optional[AppConfig] = None
_config_mtime: float = 0.0
_config_loaded_path: Optional[Path] = None


def find_config_file() -> Path:
    """Find the configuration file location."""
    env_path = os.getenv("CONFIG_PATH")
    if env_path:
        p = Path(env_path)
        if p.exists():
            return p

    candidates = [
        Path("config/config.yaml"),
        Path("../config/config.yaml"),
        Path(__file__).resolve().parents[2] / "config" / "config.yaml",
    ]
    for c in candidates:
        if c.exists():
            return c

    return Path("config/config.yaml")


def load_config(config_path: Optional[Path | str] = None, force_reload: bool = False) -> AppConfig:
    """Load configuration from YAML file or return cached instance."""
    global _config_instance, _config_mtime, _config_loaded_path

    path = Path(config_path) if config_path else find_config_file()

    if not path.exists():
        if _config_instance is None:
            _config_instance = AppConfig()
        return _config_instance

    current_mtime = path.stat().st_mtime
    if not force_reload and _config_instance is not None and _config_mtime == current_mtime:
        return _config_instance

    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}

    if "COCKPIT_HOST" in os.environ:
        data.setdefault("cockpit", {})["host"] = os.environ["COCKPIT_HOST"]
    if "COCKPIT_PORT" in os.environ:
        data.setdefault("cockpit", {})["port"] = int(os.environ["COCKPIT_PORT"])

    _config_instance = AppConfig(**data)
    _config_mtime = current_mtime
    _config_loaded_path = path
    return _config_instance


def get_config(force_reload: bool = False) -> AppConfig:
    """Convenience getter returning active AppConfig."""
    global _config_instance, _config_mtime, _config_loaded_path
    if not force_reload and _config_loaded_path and _config_loaded_path.exists():
        current_mtime = _config_loaded_path.stat().st_mtime
        if current_mtime != _config_mtime:
            return load_config(_config_loaded_path, force_reload=True)

    if _config_instance is None:
        return load_config(force_reload=force_reload)
    return _config_instance


def set_config(config: AppConfig) -> None:
    """Override active config directly (used in tests)."""
    global _config_instance
    _config_instance = config
