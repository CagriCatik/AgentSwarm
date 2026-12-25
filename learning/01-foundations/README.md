# 01 — Foundations: build the deterministic baseline

**Status:** Ready  
**Environment:** Python 3.11+, standard library only.

## Objective

Distinguish a known algorithm from a task that truly needs a model. Parse synthetic telemetry, calculate the incident severity with explicit rules, preserve evidence and generate a machine-readable report. The output is a factual observation, not an asserted root cause.

## Example scenario

A checkout service has elevated error rates and latency. A second service is degraded and another is healthy. This is a fixed workflow whose results can be checked without AI.

```mermaid
flowchart LR
  A[JSON fixture] --> B[Validate schema and bounds]
  B --> C[Classify each service]
  C --> D[Aggregate findings]
  D --> E[Evidence-backed JSON report]
```

| Severity | Error rate | p99 latency |
|---|---:|---:|
| critical | >= 5% | >= 1000 ms |
| degraded | >= 2% | >= 500 ms |
| healthy | otherwise | otherwise |

Either threshold triggers its severity; critical takes precedence. These thresholds are invented for this lab, not production SLOs.

## Run

From the repository root:

```bash
python learning/01-foundations/run.py
python learning/01-foundations/run.py learning/01-foundations/fixtures/telemetry.json
python -m unittest discover -s learning/01-foundations -p "test_*.py" -v
```

The expected result is an overall `critical` status, with checkout critical, knowledge degraded and inventory healthy. The output is sorted by service name, and source evidence IDs identify the fixture records. No model or framework is loaded.

## Files

- `incident.py`: immutable metrics, validation, threshold policy, report generation.
- `run.py`: file-read / command-line adapter.
- `fixtures/telemetry.json`: synthetic reproducible input.
- `fixtures/expected_report.json`: golden output.
- `test_incident.py`: offline behavioral and boundary tests.

## Exercises

1. Run the fixture and explain why an LLM adds no value to this decision.
2. Change a copy of the input to an exactly 5% error rate; predict the outcome before running.
3. Add a case where latency is critical but error rate is healthy.
4. Insert an invalid negative latency or duplicate service; confirm it is rejected.
5. Explain why a severity finding cannot prove a root cause. List two kinds of evidence needed for diagnosis.
6. Write a new fixture with a healthy overall result, and add an independent expected output.

## Completion criteria

- Golden output matches exactly, including evidence IDs.
- Missing, duplicated, non-finite, invalid and out-of-range values are rejected.
- Exact thresholds are covered; stable ordering does not depend on input ordering.
- No model, network, database or third-party dependency is involved.
- The report never claims a remediation was executed or a root cause was confirmed.

Reference: [Anthropic — Building effective AI agents](https://www.anthropic.com/research/building-effective-agents).
