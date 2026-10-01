# 06 — Multi-Agent Execution Flow

## Operational Triage Pipeline

When an operational directive or incident investigation is triggered, the Coordinator orchestrates a 4-phase pipeline across specialist swarm agents. Each phase is a discrete A2A delegation, and each agent independently invokes FastMCP tools to gather evidence and execute mutations.

```mermaid
sequenceDiagram
    autonumber
    actor OP as Operator / Cockpit UI
    participant COORD as Coordinator Orchestrator
    participant ANL as Analyst Agent (:8101)
    participant KNOW as Knowledge Agent (:8102)
    participant EXEC as Executor Agent (:8103)
    participant REV as Reviewer Agent (:8104)
    participant MCP as FastMCP Server (:8000)

    OP->>COORD: Trigger Directive (e.g. "Investigate auth-service latency spike and remediate")

    rect rgb(30, 41, 59)
    Note over COORD,ANL: Phase 1 — Telemetry & Anomaly Diagnosis
    COORD->>ANL: A2A: Triage telemetry for auth-service
    ANL->>MCP: get_system_metrics("auth-service")
    MCP-->>ANL: p99 latency: 420ms, error rate: 5.2%
    ANL->>MCP: analyze_system_telemetry("auth-service")
    MCP-->>ANL: Anomaly: LATENCY_BREACH (Affected: auth-service)
    ANL-->>COORD: AnalystResult (Pydantic model)
    end

    rect rgb(30, 41, 59)
    Note over COORD,KNOW: Phase 2 — Policy & Playbook Retrieval
    COORD->>KNOW: A2A: Search playbook for LATENCY_BREACH
    KNOW->>MCP: search_knowledge_base("incident response latency breach")
    MCP-->>KNOW: Match: incident_response_playbook.md (score: 0.95)
    KNOW->>MCP: get_knowledge_document("incident_response_playbook")
    MCP-->>KNOW: Prescribed rules: restart service, scale pods, review audit logs
    KNOW-->>COORD: KnowledgeResult (Pydantic model)
    end

    rect rgb(30, 41, 59)
    Note over COORD,EXEC: Phase 3 — Action Execution & Remediation
    COORD->>EXEC: A2A: Execute restart_service on auth-service
    EXEC->>MCP: execute_swarm_action("RESTART_SERVICE", "auth-service", {"graceful": true})
    MCP-->>EXEC: Status: EXECUTED, Action ID: ACT-842109
    EXEC-->>COORD: ExecutorResult (Pydantic model)
    end

    rect rgb(30, 41, 59)
    Note over COORD,REV: Phase 4 — Security & Compliance Audit
    COORD->>REV: A2A: Evaluate compliance for auth-service restart
    REV->>MCP: audit_compliance("auth-service", {"action": "RESTART_SERVICE"})
    MCP-->>REV: Compliant: true, Risk: LOW, Audit ID: AUD-99210
    REV-->>COORD: ReviewerResult (Pydantic model)
    end

    COORD->>COORD: LLM Grounded Synthesis (merge 4 specialist reports)
    COORD-->>OP: Grounded Executive Resolution (Markdown + Citations)
```

## Stepwise Decision Logic

```mermaid
flowchart TD
    START["Receive User Directive"] --> ANL_CALL["Phase 1: Call Analyst Agent via A2A"]
    ANL_CALL --> ANL_EVAL{"Anomaly Detected?"}
    
    ANL_EVAL -->|Yes| KNOW_CALL["Phase 2: Call Knowledge Agent via A2A"]
    ANL_EVAL -->|No| SYNTH_NOMINAL["Phase 3: Synthesize Nominal Status Report"]

    KNOW_CALL --> ACTION_EVAL{"Remediation Recommended?"}
    ACTION_EVAL -->|Yes| EXEC_CALL["Phase 3: Call Executor Agent via A2A"]
    ACTION_EVAL -->|No| REV_CALL["Phase 4: Call Reviewer Agent via A2A"]

    EXEC_CALL --> REV_CALL
    REV_CALL --> SYNTH_FULL["Synthesize Complete Operational Resolution"]
```
