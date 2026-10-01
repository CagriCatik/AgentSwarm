"""Execution orchestrator runner linking Coordinator pipeline to the Execution Event Bus in AgentSwarm."""

import time
import traceback
from typing import Optional
from backend.common.config import get_config
from backend.common.logging import get_logger, set_trace_id
from backend.cli.chat import create_cli_coordinator
from backend.api.execution_bus import RunRecord

logger = get_logger("ui_api_runner")


def execute_run(record: RunRecord, model_override: Optional[str] = None) -> None:
    """Execute complete coordinator workflow synchronously in a background thread."""
    set_trace_id(record.trace_id)
    start_total = time.perf_counter()
    active_model = model_override or get_config().ollama.model
    coordinator = create_cli_coordinator(active_model)
    orchestrator = coordinator.orchestrator
    message = record.message.strip()

    try:
        # 1. User query start
        record.publish_event(
            "component_started",
            component_id="user",
            status="success",
            data={"query": message},
        )
        record.publish_event(
            "protocol_call_started",
            source="user",
            target="coordinator",
            protocol="user",
            operation="submit_inquiry",
        )
        record.publish_event(
            "protocol_call_completed",
            source="user",
            target="coordinator",
            protocol="user",
            operation="submit_inquiry",
            duration_ms=12.0,
        )

        # 2. Coordinator begins
        coord_start = time.perf_counter()
        record.publish_event(
            "component_started",
            component_id="coordinator",
            status="running",
            data={"model": orchestrator.model_name, "query": message},
        )

        # Step 1: Analyst Agent via A2A
        record.publish_event(
            "protocol_call_started",
            source="coordinator",
            target="analyst-agent",
            protocol="a2a",
            operation="request_analysis",
            data={"inquiry": message},
        )
        record.publish_event(
            "component_started",
            component_id="analyst-agent",
            status="running",
            data={"inquiry": message},
        )
        record.publish_event(
            "protocol_call_started",
            source="analyst-agent",
            target="swarm-mcp",
            protocol="mcp",
            operation="analyze_system_telemetry",
        )

        t_analyst = time.perf_counter()
        analyst_data = orchestrator.request_analysis(message)
        analyst_duration = (time.perf_counter() - t_analyst) * 1000

        record.publish_event(
            "protocol_call_completed",
            source="analyst-agent",
            target="swarm-mcp",
            protocol="mcp",
            operation="analyze_system_telemetry",
            duration_ms=round(analyst_duration * 0.5, 1),
        )
        record.publish_event(
            "component_completed",
            component_id="analyst-agent",
            status="success",
            duration_ms=round(analyst_duration, 1),
            data=analyst_data,
        )
        record.publish_event(
            "protocol_call_completed",
            source="coordinator",
            target="analyst-agent",
            protocol="a2a",
            operation="request_analysis",
            duration_ms=round(analyst_duration, 1),
        )

        # Step 2: Knowledge Agent via A2A
        record.publish_event(
            "protocol_call_started",
            source="coordinator",
            target="knowledge-agent",
            protocol="a2a",
            operation="request_knowledge",
            data={"query": message},
        )
        record.publish_event(
            "component_started",
            component_id="knowledge-agent",
            status="running",
            data={"query": message},
        )
        record.publish_event(
            "protocol_call_started",
            source="knowledge-agent",
            target="swarm-mcp",
            protocol="mcp",
            operation="search_knowledge_base",
        )

        t_know = time.perf_counter()
        knowledge_data = orchestrator.request_knowledge(message)
        know_duration = (time.perf_counter() - t_know) * 1000

        record.publish_event(
            "protocol_call_completed",
            source="knowledge-agent",
            target="swarm-mcp",
            protocol="mcp",
            operation="search_knowledge_base",
            duration_ms=round(know_duration * 0.5, 1),
        )
        record.publish_event(
            "component_completed",
            component_id="knowledge-agent",
            status="success",
            duration_ms=round(know_duration, 1),
            data=knowledge_data,
        )
        record.publish_event(
            "protocol_call_completed",
            source="coordinator",
            target="knowledge-agent",
            protocol="a2a",
            operation="request_knowledge",
            duration_ms=round(know_duration, 1),
        )

        # Step 3: Executor Agent via A2A
        record.publish_event(
            "protocol_call_started",
            source="coordinator",
            target="executor-agent",
            protocol="a2a",
            operation="request_execution",
            data={"task": message},
        )
        record.publish_event(
            "component_started",
            component_id="executor-agent",
            status="running",
            data={"task": message},
        )
        record.publish_event(
            "protocol_call_started",
            source="executor-agent",
            target="swarm-mcp",
            protocol="mcp",
            operation="execute_swarm_action",
        )

        t_exec = time.perf_counter()
        executor_data = orchestrator.request_execution(message)
        exec_duration = (time.perf_counter() - t_exec) * 1000

        record.publish_event(
            "protocol_call_completed",
            source="executor-agent",
            target="swarm-mcp",
            protocol="mcp",
            operation="execute_swarm_action",
            duration_ms=round(exec_duration * 0.5, 1),
        )
        record.publish_event(
            "component_completed",
            component_id="executor-agent",
            status="success",
            duration_ms=round(exec_duration, 1),
            data=executor_data,
        )
        record.publish_event(
            "protocol_call_completed",
            source="coordinator",
            target="executor-agent",
            protocol="a2a",
            operation="request_execution",
            duration_ms=round(exec_duration, 1),
        )

        # Step 4: Reviewer Agent via A2A
        record.publish_event(
            "protocol_call_started",
            source="coordinator",
            target="reviewer-agent",
            protocol="a2a",
            operation="request_review",
            data={"subject": message},
        )
        record.publish_event(
            "component_started",
            component_id="reviewer-agent",
            status="running",
            data={"subject": message},
        )
        record.publish_event(
            "protocol_call_started",
            source="reviewer-agent",
            target="swarm-mcp",
            protocol="mcp",
            operation="audit_compliance",
        )

        t_rev = time.perf_counter()
        reviewer_data = orchestrator.request_review(message)
        rev_duration = (time.perf_counter() - t_rev) * 1000

        record.publish_event(
            "protocol_call_completed",
            source="reviewer-agent",
            target="swarm-mcp",
            protocol="mcp",
            operation="audit_compliance",
            duration_ms=round(rev_duration * 0.5, 1),
        )
        record.publish_event(
            "component_completed",
            component_id="reviewer-agent",
            status="success",
            duration_ms=round(rev_duration, 1),
            data=reviewer_data,
        )
        record.publish_event(
            "protocol_call_completed",
            source="coordinator",
            target="reviewer-agent",
            protocol="a2a",
            operation="request_review",
            duration_ms=round(rev_duration, 1),
        )

        # Step 5: Final Synthesis
        t_synth = time.perf_counter()
        final_answer = orchestrator.generate_final_answer(
            message,
            analyst_data=analyst_data,
            knowledge_data=knowledge_data,
            executor_data=executor_data,
            reviewer_data=reviewer_data,
        )
        synth_duration = (time.perf_counter() - t_synth) * 1000
        coord_total = (time.perf_counter() - coord_start) * 1000

        record.publish_event(
            "component_completed",
            component_id="coordinator",
            status="success",
            duration_ms=round(coord_total, 1),
            data={"synthesis_duration_ms": round(synth_duration, 1)},
        )

        # Step 6: Output Component
        record.publish_event(
            "protocol_call_started",
            source="coordinator",
            target="output",
            protocol="application",
            operation="emit_resolution",
        )
        record.publish_event(
            "component_started",
            component_id="output",
            status="success",
            data={"resolution": final_answer},
        )
        record.publish_event(
            "protocol_call_completed",
            source="coordinator",
            target="output",
            protocol="application",
            operation="emit_resolution",
            duration_ms=5.0,
        )
        record.publish_event(
            "component_completed",
            component_id="output",
            status="success",
            duration_ms=5.0,
        )

        # Finish run
        total_time = (time.perf_counter() - start_total) * 1000
        record.status = "success"
        record.final_answer = final_answer
        record.duration_ms = round(total_time, 1)

        record.publish_event(
            "run_finished",
            status="success",
            duration_ms=round(total_time, 1),
            data={"final_answer": final_answer},
        )

    except Exception as e:
        logger.error(f"Error executing swarm run {record.run_id}: {e}\n{traceback.format_exc()}")
        record.status = "error"
        record.error = str(e)
        record.final_answer = f"Fehler bei der Swarm-Orchestrierung: {str(e)}"

        record.publish_event(
            "component_completed",
            component_id="coordinator",
            status="error",
            error=str(e),
        )
        record.publish_event(
            "run_finished",
            status="error",
            error=str(e),
            data={"final_answer": record.final_answer},
        )
