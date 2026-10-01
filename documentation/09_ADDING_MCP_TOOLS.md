# Blueprint: Adding Tools to the AgentSwarm FastMCP Server

This guide provides a step-by-step walkthrough for adding new tools and resources to the **AgentSwarm FastMCP Server** ([`backend/mcp_server/`](file:///c:/Users/mccat/Desktop/LogiLink/backend/mcp_server/)) and binding them to specialist agents in AgentSwarm.

---

## Tool Lifecycle in AgentSwarm

When an agent invokes a tool over FastMCP, execution flows through 5 clean architectural layers:

```mermaid
flowchart LR
    AGENT["Specialist Agent<br/>smolagents"] -->|"1. Python @tool Call"| FACTORY["McpToolFactory<br/>mcp_factory.py"]
    FACTORY -->|"2. call_tool: name, args"| MCP["FastMCP Server<br/>server.py"]
    MCP -->|"3. Invoke Handler"| HANDLER["Tool Handler<br/>tools/"]
    HANDLER -->|"4. Business Logic"| SERVICE["Application Service<br/>application/"]
    SERVICE -->|"5. Data Query"| REPO["Repository / Adapter<br/>adapters/"]
```

---

## Step-by-Step Implementation Guide

In this walkthrough, we will implement an example tool: `calculate_route_carbon_footprint`.

---

### Step 1: Implement the Domain or Application Service

If the tool requires new business logic or data access, implement or extend the service in [`backend/application/`](file:///c:/Users/mccat/Desktop/LogiLink/backend/application/):

```python
# backend/application/carbon_service.py
from typing import Any

class CarbonCalculationService:
    """Calculates estimated transport CO2 emissions based on mode and distance."""

    EMISSION_FACTORS = {
        "AIR": 0.50,      # kg CO2 / ton-km
        "ROAD": 0.12,     # kg CO2 / ton-km
        "RAIL": 0.03,     # kg CO2 / ton-km
        "MARITIME": 0.015 # kg CO2 / ton-km
    }

    def calculate_emissions(self, transport_mode: str, distance_km: float, weight_kg: float) -> dict[str, Any]:
        factor = self.EMISSION_FACTORS.get(transport_mode.upper(), 0.12)
        weight_tons = weight_kg / 1000.0
        total_kg_co2 = round(distance_km * weight_tons * factor, 2)
        return {
            "transport_mode": transport_mode.upper(),
            "distance_km": distance_km,
            "weight_kg": weight_kg,
            "total_co2_kg": total_kg_co2,
            "rating": "LOW" if total_kg_co2 < 50 else "MODERATE" if total_kg_co2 < 200 else "HIGH"
        }
```

---

### Step 2: Register Dependency in `dependencies.py`

Register the singleton or factory in [`backend/mcp_server/dependencies.py`](file:///c:/Users/mccat/Desktop/LogiLink/backend/mcp_server/dependencies.py):

```python
# backend/mcp_server/dependencies.py
from backend.application.carbon_service import CarbonCalculationService

_carbon_service = None

def get_carbon_service() -> CarbonCalculationService:
    global _carbon_service
    if _carbon_service is None:
        _carbon_service = CarbonCalculationService()
    return _carbon_service
```

---

### Step 3: Implement Tool Handler in `backend/mcp_server/tools/`

Create or extend a domain handler file in [`backend/mcp_server/tools/`](file:///c:/Users/mccat/Desktop/LogiLink/backend/mcp_server/tools/):

```python
# backend/mcp_server/tools/carbon.py
from typing import Any
from backend.mcp_server.dependencies import get_carbon_service

def handle_calculate_route_carbon_footprint(
    transport_mode: str,
    distance_km: float,
    weight_kg: float = 1000.0
) -> dict[str, Any]:
    """Execute carbon calculation and return JSON-serializable dictionary."""
    service = get_carbon_service()
    return service.calculate_emissions(
        transport_mode=transport_mode,
        distance_km=distance_km,
        weight_kg=weight_kg,
    )
```

---

### Step 4: Register Tool on `FastMCP` Server

Expose the handler on the FastMCP instance in [`backend/mcp_server/server.py`](file:///c:/Users/mccat/Desktop/LogiLink/backend/mcp_server/server.py):

```python
# backend/mcp_server/server.py
from backend.mcp_server.tools.carbon import handle_calculate_route_carbon_footprint

def create_mcp_server() -> FastMCP:
    server = FastMCP(
        name="Logistics-MCP-Server",
        host=config.mcp.host,
        port=config.mcp.port,
    )

    # Register new tool
    @server.tool(
        name="calculate_route_carbon_footprint",
        description="Estimate transport CO2 emissions given mode (AIR, ROAD, RAIL, MARITIME), distance in km, and cargo weight in kg."
    )
    def calculate_route_carbon_footprint(
        transport_mode: str,
        distance_km: float,
        weight_kg: float = 1000.0
    ) -> dict[str, Any]:
        return handle_calculate_route_carbon_footprint(transport_mode, distance_km, weight_kg)

    return server
```

> [!TIP]
> FastMCP automatically extracts parameter schemas, types, and descriptions from Python type hints and docstrings. Clear descriptions ensure smolagents and local LLMs select and parameterize the tool accurately.

---

### Step 5: Wire Tool into `smolagents` via `McpToolFactory`

To allow specialist agents to invoke this FastMCP tool, add the wrapper in [`backend/agents/shared/mcp_factory.py`](file:///c:/Users/mccat/Desktop/LogiLink/backend/agents/shared/mcp_factory.py):

```python
# backend/agents/shared/mcp_factory.py
class McpToolFactory:
    def create_carbon_tools(self) -> list[Tool]:
        server = self.server

        @tool
        def calculate_route_carbon_footprint(transport_mode: str, distance_km: float, weight_kg: float = 1000.0) -> str:
            """Estimate transport CO2 emissions based on mode, distance, and weight.

            Args:
                transport_mode: Shipping method ('AIR', 'ROAD', 'RAIL', 'MARITIME').
                distance_km: Travel distance in kilometers.
                weight_kg: Total cargo mass in kilograms (default: 1000.0).
            """
            coro = server.call_tool("calculate_route_carbon_footprint", {
                "transport_mode": transport_mode,
                "distance_km": distance_km,
                "weight_kg": weight_kg
            })
            _, structured = _run_async(coro)
            return json.dumps(structured, indent=2)

        return [calculate_route_carbon_footprint]
```

Expose convenience helper at module level:

```python
def get_carbon_mcp_tools(server: Optional[FastMCP] = None) -> list[Tool]:
    return McpToolFactory(server).create_carbon_tools()
```

---

### Step 6: Attach Tool to a Specialist Agent & Update Prompts

1. Pass the tools into the agent during `__init__`:

```python
# In your agent class (e.g. backend/agents/shipment/agent.py or backend/agents/dummy/agent.py)
from backend.agents.shared.mcp_factory import get_carbon_mcp_tools

class MyAgent:
    def __init__(self, mcp_server=None, ...):
        self.tools = get_shipment_mcp_tools(mcp_server) + get_carbon_mcp_tools(mcp_server)
        self.agent = ToolCallingAgent(tools=self.tools, ...)
```

2. Update the agent's prompt in [`config/config.yaml`](file:///c:/Users/mccat/Desktop/LogiLink/config/config.yaml) to inform the LLM when to use the tool:

```yaml
prompts:
  my_agent: |
    You are a logistics specialist.
    Available Tools:
    - calculate_route_carbon_footprint: Use when the user asks about environmental impact, green corridors, or CO2 ratings.
```

---

### Step 7: How to Expose MCP Resources (Optional)

In addition to callable tools, FastMCP supports read-only URI resources (e.g. `logistics://sop/{document_id}` or `logistics://contract/{carrier}`):

```python
# In backend/mcp_server/server.py
@server.resource("logistics://emissions/{region_code}")
def get_regional_emission_standards(region_code: str) -> str:
    """Return markdown documentation of environmental compliance regulations."""
    return f"# Regional Standard: {region_code.upper()}\nMaximum threshold: 100 kg CO2 / leg."
```

---

## Testing & Verification Checklist

1. **Direct FastMCP Tool Call Test**:
   ```python
   import asyncio
   from backend.mcp_server.server import create_mcp_server

   def test_mcp_carbon_tool():
       server = create_mcp_server()
       coro = server.call_tool("calculate_route_carbon_footprint", {
           "transport_mode": "ROAD",
           "distance_km": 150.0,
           "weight_kg": 2000.0,
       })
       _, result = asyncio.run(coro)
       assert result["total_co2_kg"] == 36.0
       assert result["rating"] == "LOW"
   ```

2. **smolagents Integration Test**:
   ```python
   from backend.agents.shared.mcp_factory import get_carbon_mcp_tools

   def test_mcp_factory_carbon_tool():
       tools = get_carbon_mcp_tools()
       assert len(tools) == 1
       result_json = tools[0](transport_mode="AIR", distance_km=500.0, weight_kg=1000.0)
       assert "total_co2_kg" in result_json
   ```

3. **Run Server Standalone**:
   ```powershell
   python main.py --mode=mcp-server
   ```
   Inspect logs confirming:
   ```
   Starting Logistics MCP Server on 127.0.0.1:8000...
   ```

---

## Related Documentation

- [04 — Model Context Protocol (MCP)](documentation/04_MCP.md) — Architecture, registered tools, and resource catalog.
- [08 — Adding New Specialist Agents](documentation/08_ADDING_NEW_AGENTS.md) — Creating new agent cards, executors, and A2A Starlette microservices.

