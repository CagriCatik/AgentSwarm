# Blueprint: Adding a New Specialist Agent to AgentSwarm

This guide details how to implement and integrate a new specialist agent into the AgentSwarm multi-agent swarm using the **Custom Blueprint Agent (`backend/agents/custom/`)** as an architectural template.

---

## Architecture Overview of a Specialist Agent

Every specialist agent in AgentSwarm adheres to the following decoupled 4-file pattern:

```
backend/agents/<agent_name>/
├── __init__.py       # Package exports (Agent, Card, Executor, Server)
├── card.py           # Google A2A AgentCard & skill registrations
├── agent.py          # smolagents ToolCallingAgent runtime & tool wiring
├── executor.py       # A2A AgentExecutor request/response handler
└── server.py         # Starlette HTTP & JSON-RPC 2.0 microservice app
```

---

## Step-by-Step Implementation Guide

### Step 1: Define Structured Output Model

Create or add your agent's response schema in `backend/agents/shared/result_models.py`:

```python
from pydantic import BaseModel, Field

class CustomDomainResult(BaseModel):
    status: str = Field(default="SUCCESS", description="Operation status")
    agent_name: str = Field(default="Custom Specialist Agent")
    task_input: str = Field(..., description="Echo or summary of input")
    recommendations: list[str] = Field(default_factory=list)
    summary: str = Field(..., description="Actionable operational summary")
```

---

### Step 2: Configure Endpoints & System Prompts

Add the endpoint configuration and system prompt in `config/config.yaml`:

```yaml
# In config/config.yaml
agents:
  custom_agent:
    host: "127.0.0.1"
    port: 8106

prompts:
  custom_agent: |
    You are a custom domain specialist.
    Your responsibility is to analyze domain inquiries and call tools when needed.
    When finished, call the tool 'final_answer' with the JSON result.
```

And expose them in `backend/common/config.py`:

```python
class AgentsSettings(BaseModel):
    # ...
    custom_agent: AgentEndpointSettings = Field(default_factory=lambda: AgentEndpointSettings(port=8106))

class PromptsSettings(BaseModel):
    # ...
    custom_agent: str = Field(default="")
```

---

### Step 3: Implement Agent Package (`backend/agents/<agent_name>/`)

#### 1. `card.py` — A2A Discovery Card
```python
from a2a.types import AgentCard, AgentSkill

def create_custom_agent_card() -> AgentCard:
    return AgentCard(
        name="Custom Agent",
        description="Specialist for custom domain operations.",
        version="0.1.0",
        skills=[
            AgentSkill(id="custom_skill", name="custom_skill", description="Executes domain task."),
        ],
    )
```

#### 2. `agent.py` — Agent Runtime
```python
from smolagents import ToolCallingAgent, tool
from backend.agents.shared.model_factory import create_ollama_model
from backend.common.config import get_config

class CustomAgent:
    def __init__(self, model=None, system_prompt=None):
        self.model = model or create_ollama_model()
        self._custom_system_prompt = system_prompt
        cfg_prompt = get_config().prompts.custom_agent
        self.system_prompt = system_prompt or (cfg_prompt if cfg_prompt else "DEFAULT PROMPT")
        self.agent = ToolCallingAgent(
            tools=[...],
            model=self.model,
            instructions=self.system_prompt,
        )

    def _refresh_system_prompt_if_needed(self):
        if self._custom_system_prompt:
            return
        cfg_prompt = get_config().prompts.custom_agent
        if cfg_prompt and cfg_prompt != self.system_prompt:
            self.system_prompt = cfg_prompt
            self.agent.instructions = cfg_prompt
            self.agent.memory.system_prompt.system_prompt = self.agent.initialize_system_prompt()

    def process(self, query: str):
        self._refresh_system_prompt_if_needed()
        return self.agent.run(query)
```

#### 3. `executor.py` — A2A Request Handler
```python
from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from a2a.types import Message, Part, Role

class CustomAgentExecutor(AgentExecutor):
    def __init__(self, agent=None):
        self.agent = agent or CustomAgent()

    async def execute(self, context: RequestContext, event_queue: EventQueue):
        user_input = context.get_user_input()
        result = self.agent.process(user_input)
        msg = Message(role=Role.ROLE_AGENT, parts=[Part(text=result.model_dump_json())])
        await event_queue.enqueue_event(msg)
```

#### 4. `server.py` — Starlette Microservice
```python
from starlette.applications import Starlette
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.tasks import InMemoryTaskStore

def create_custom_a2a_app(agent=None) -> Starlette:
    card = create_custom_agent_card()
    executor = CustomAgentExecutor(agent=agent)
    handler = DefaultRequestHandler(executor, InMemoryTaskStore(), card)
    return Starlette(routes=[*create_agent_card_routes(card), *create_jsonrpc_routes(handler, rpc_url="/")])
```

---

### Step 4: Register with Coordinator Orchestrator

In `backend/agents/coordinator/orchestrator.py`:

```python
# Register in _init_default_registry:
if not self.registry.get("custom_agent"):
    self.registry.register(
        "custom_agent",
        AgentDescriptor(
            name="Custom Agent",
            url=config.agents.custom_agent.url,
            skills=["custom_skill"],
            description="Specialist for custom domain operations.",
        ),
    )

# Add delegation method:
def request_custom_action(self, task_input: str) -> dict[str, Any]:
    agent_desc = self.registry.get("custom_agent")
    return self.a2a_client.send_message(agent_desc.url, task_input)
```

---

### Step 5: Add CLI and Server Launchers

In `main.py`:
1. Add `run_custom_server(port, host)` using `uvicorn.run(create_custom_a2a_app(), ...)`.
2. Add `"custom-server"` to `parser.add_argument("--mode")` choices.

In `backend/cli/chat.py`:
Add the in-process app route inside `create_cli_coordinator()` so CLI and unit tests can run without separate network daemons.

---

## Related Documentation

- [04 — Model Context Protocol (MCP)](documentation/04_MCP.md) — Architecture, registered tools, and resource catalog.
- [09 — Adding Tools to FastMCP Server](documentation/09_ADDING_MCP_TOOLS.md) — Step-by-step guide for creating and exposing tools to specialist agents.

