"""Automated E2E Realistic Scenario Test Suite for AgentSwarm Multi-Agent System."""

import re
import sys
from pathlib import Path

# Add project root to sys.path
base_path = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(base_path))

from backend.mcp_server.server import create_mcp_server
from backend.cli.chat import create_cli_coordinator
from backend.common.logging import setup_logging


def test_mcp_tools():
    """Verify AgentSwarm MCP tools directly against the data layer."""
    print("\n--- [MCP DATA LAYER VERIFICATION] ---")
    server = create_mcp_server()
    import asyncio

    # 1. Swarm health
    _, health = asyncio.run(server.call_tool("get_swarm_health", {}))
    assert health["status"] in ("ok", "HEALTHY", "healthy")
    assert health["system"] == "AgentSwarm"
    print(f"[PASS] Swarm health verified: {health['system']} (status: {health['status']})")

    # 2. System metrics
    _, metrics = asyncio.run(server.call_tool("get_system_metrics", {"cluster_id": ""}))
    assert "metrics" in metrics
    assert any(m["service_name"] == "auth-service" for m in metrics["metrics"])
    print(f"[PASS] System metrics for cluster: {len(metrics['metrics'])} records found")

    # 3. Telemetry analysis
    _, diag = asyncio.run(server.call_tool("analyze_system_telemetry", {"cluster_id": ""}))
    assert "total_services" in diag
    assert "anomalies_detected" in diag
    print(f"[PASS] Telemetry analysis: total={diag['total_services']} anomalies={diag['anomalies_detected']}")

    # 4. Knowledge search & retrieval
    _, search_res = asyncio.run(server.call_tool("search_knowledge_base", {"query": "incident"}))
    assert "results" in search_res
    assert len(search_res["results"]) > 0
    doc_id = search_res["results"][0]["document_id"]
    print(f"[PASS] Knowledge search matched {len(search_res['results'])} docs, top: {doc_id}")

    _, doc_content = asyncio.run(server.call_tool("get_knowledge_document", {"document_id": doc_id}))
    assert doc_content.get("found") is True
    assert "document" in doc_content
    assert len(doc_content["document"]["content"]) > 50
    print(f"[PASS] Knowledge document retrieved: {doc_id} ({len(doc_content['document']['content'])} bytes)")

    # 5. Action execution
    _, act_res = asyncio.run(server.call_tool("execute_swarm_action", {
        "action_type": "RESTART_SERVICE",
        "target": "auth-service",
        "parameters": {"force": True},
    }))
    assert act_res["status"] in ("SUCCESS", "EXECUTED")
    assert act_res["action_id"].startswith("ACT-")
    print(f"[PASS] Swarm action executed: {act_res['action_id']} status={act_res['status']}")

    # 6. Compliance audit
    _, audit_res = asyncio.run(server.call_tool("audit_compliance", {
        "subject": "auth-service",
        "context": {"policies": ["incident_response_playbook", "data_governance_policy"]},
    }))
    assert audit_res["audit_id"].startswith("AUD-")
    assert "passed" in audit_res or "compliant" in audit_res
    print(f"[PASS] Compliance audit completed: {audit_res['audit_id']} passed={audit_res.get('passed')}")

    print("[SUCCESS] All AgentSwarm MCP tools verified successfully!")


def test_coordinator_scenarios():
    """Verify complete coordinator orchestrations for AgentSwarm operational scenarios."""
    print("\n--- [COORDINATOR E2E SCENARIO TESTS] ---")
    setup_logging()
    coordinator = create_cli_coordinator()
    orchestrator = coordinator.orchestrator

    EMOJI_REGEX = re.compile(r"[\U00010000-\U0010ffff\uD800-\uDFFF\u2600-\u27BF]")

    scenarios = [
        {
            "id": "INCIDENT-AUTH",
            "query": "Investigate auth-service latency spike and apply remediation",
            "target": "auth-service",
        },
        {
            "id": "AUDIT-PIPELINE",
            "query": "Audit data-pipeline for PII and compliance rules",
            "target": "data-pipeline",
        },
        {
            "id": "METRICS-OVERVIEW",
            "query": "Analyze cluster telemetry status across all monitored services",
            "target": "cluster",
        },
    ]

    for sc in scenarios:
        sc_id = sc["id"]
        print(f"\n>> Testing Swarm Scenario: {sc_id} ('{sc['query']}')...")

        # Step 1: Analyst telemetry triage
        anl_data = orchestrator.request_analysis(sc["query"])
        assert anl_data is not None, "Analyst triage should return data"
        print(f"  [OK] Analyst Triage: service={anl_data.get('service')} status={anl_data.get('status')}")

        # Step 2: Knowledge retrieval
        know_data = orchestrator.request_knowledge(sc["query"])
        assert know_data is not None, "Knowledge retrieval should return data"
        print(f"  [OK] Knowledge Base: docs={know_data.get('matched_documents')}")

        # Step 3: Action execution if remediation recommended
        exec_data = orchestrator.request_execution(f"restart_service target={sc['target']}")
        assert exec_data is not None, "Action execution should return result"
        print(f"  [OK] Executor Action: id={exec_data.get('action_id')} status={exec_data.get('status')}")

        # Step 4: Compliance audit review
        rev_data = orchestrator.request_review(sc["target"])
        assert rev_data is not None, "Reviewer audit should return result"
        print(f"  [OK] Reviewer Audit: id={rev_data.get('audit_id')} compliant={rev_data.get('compliant')}")

        # Step 5: Deterministic synthesis verification
        fallback_text = orchestrator._deterministic_fallback_answer(
            sc["query"], anl_data, know_data, exec_data, rev_data
        )

        # Verify ZERO emojis in synthesis text
        emojis_found = EMOJI_REGEX.findall(fallback_text)
        assert not emojis_found, f"Found emojis in fallback text for {sc_id}: {emojis_found}"
        assert len(fallback_text) > 100
        print(f"  [OK] Zero Emojis verified in synthesis text ({len(fallback_text)} chars)")
        print(f"  [SAMPLE SYNTHESIS]:\n" + "\n".join("    " + l for l in fallback_text.splitlines()[:5]))

    print("\n[SUCCESS] All AgentSwarm coordinator operational scenarios passed perfectly!")


if __name__ == "__main__":
    test_mcp_tools()
    test_coordinator_scenarios()
