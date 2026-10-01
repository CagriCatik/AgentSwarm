# 03 — LLM Inference (Ollama)

## Purpose

**AgentSwarm** connects to LLM inference via Ollama's OpenAI-compatible `/v1` endpoint, enabling complete local privacy, zero external API costs, and deterministic testing. Cloud models are also supported via the same interface.

## Integration Architecture

```mermaid
flowchart LR
    subgraph Agents["Agent Layer"]
        COORD["Coordinator"]
        ANL["Analyst Agent"]
        KNOW["Knowledge Agent"]
        EXEC["Executor Agent"]
        REV["Reviewer Agent"]
        CUST["Custom Agent"]
    end

    subgraph Factory["Model Factory"]
        MF["create_ollama_model()<br/><i>backend/agents/shared/model_factory.py</i>"]
    end

    subgraph Inference["Inference Backend"]
        OSMODEL["OpenAIServerModel<br/><i>smolagents adapter</i>"]
        OLLAMA["Ollama Server<br/><i>http://localhost:11434/v1</i>"]
    end

    COORD --> MF
    ANL --> MF
    KNOW --> MF
    EXEC --> MF
    REV --> MF
    CUST --> MF
    MF --> OSMODEL
    OSMODEL -->|"HTTP POST /v1/chat/completions"| OLLAMA

    style OLLAMA fill:#0f172a,stroke:#34d399,stroke-width:2px,color:#f8fafc
```

## Configuration

All inference settings are centralized in `config/config.yaml`:

```yaml
ollama:
  base_url: "http://localhost:11434"
  model: "gpt-oss:120b-cloud"
  temperature: 0.1
```

## Supported Model Tiers

| Model | Type | Use Case |
|:------|:-----|:---------|
| `gpt-oss:120b-cloud` | Cloud gateway | Production-grade inference with high accuracy |
| `gpt-oss:20b-cloud` | Cloud gateway (fast) | Lower latency, snappy integration tests |
| `qwen3.5:9b` | Local (Ollama) | Fully offline, zero-cost, privacy-first |

## Model Swappability

By encapsulating model creation in `ModelFactory`, the underlying model can be switched seamlessly via:
- UI model dropdown in the header pill
- CLI command `/model <model-name>`
- Environment variable `OLLAMA_MODEL`
- Direct config override in `config/config.yaml`
