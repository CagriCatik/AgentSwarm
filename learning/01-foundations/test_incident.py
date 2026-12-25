"""Offline behavior, validation, repeatability and CLI contract tests."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

from incident import build_report, classify, parse_metric, parse_metrics, Severity

HERE = Path(__file__).parent


def row(**overrides):
    record = {
        "service": "checkout", "error_rate_pct": 0.5,
        "p99_latency_ms": 150, "evidence_id": "telemetry:checkout:001",
    }
    record.update(overrides)
    return record


class TestClassification(unittest.TestCase):
    def test_exact_thresholds_and_precedence(self):
        for errors, latency, expected in [
            (1.999, 499.999, Severity.HEALTHY),
            (2, 1, Severity.DEGRADED),
            (0, 500, Severity.DEGRADED),
            (4.999, 999.999, Severity.DEGRADED),
            (5, 1, Severity.CRITICAL),
            (0, 1000, Severity.CRITICAL),
            (2, 1000, Severity.CRITICAL),
            (100, 0, Severity.CRITICAL),
        ]:
            with self.subTest(errors=errors, latency=latency):
                self.assertEqual(classify(parse_metric(row(
                    error_rate_pct=errors, p99_latency_ms=latency))), expected)

    def test_golden_output(self):
        payload = json.loads((HERE / "fixtures/telemetry.json").read_text())
        expected = json.loads((HERE / "fixtures/expected_report.json").read_text())
        self.assertEqual(build_report(payload), expected)

    def test_input_order_independence(self):
        payload = [
            row(service="z", evidence_id="e:z"),
            row(service="a", evidence_id="e:a", error_rate_pct=5),
        ]
        self.assertEqual(build_report(payload), build_report(list(reversed(payload))))

    def test_healthy_aggregate_and_honest_root_cause(self):
        result = build_report([row()])
        self.assertEqual(result["overall_severity"], "healthy")
        self.assertEqual(result["root_cause"], "unconfirmed")
        self.assertNotIn("executed_action", result)

    def test_degraded_aggregate(self):
        result = build_report([row(error_rate_pct=2)])
        self.assertEqual(result["overall_severity"], "degraded")


class TestInputValidation(unittest.TestCase):
    def test_empty_or_invalid_payload(self):
        for payload in [[], {}, None, "[]", [1]]:
            with self.subTest(payload=payload):
                with self.assertRaises(ValueError):
                    parse_metrics(payload)

    def test_missing_and_unknown_fields(self):
        for payload in [{"service": "checkout"}, row(unexpected=1)]:
            with self.subTest(payload=payload):
                with self.assertRaises(ValueError):
                    parse_metric(payload)

    def test_numeric_invalid_values(self):
        for field, invalid_values in [
            ("error_rate_pct", [-1, 101, float("nan"), float("inf"), True, "5", None, 10**400]),
            ("p99_latency_ms", [-1, float("nan"), float("inf"), False, "100", None]),
        ]:
            for value in invalid_values:
                with self.subTest(field=field, value=value):
                    with self.assertRaises(ValueError):
                        parse_metric(row(**{field: value}))

    def test_empty_strings(self):
        for field in ["service", "evidence_id"]:
            for value in [" ", None, 42]:
                with self.subTest(field=field, value=value):
                    with self.assertRaises(ValueError):
                        parse_metric(row(**{field: value}))

    def test_duplicate_service(self):
        with self.assertRaisesRegex(ValueError, "duplicate service"):
            parse_metrics([row(), row(evidence_id="different")])

    def test_duplicate_evidence(self):
        with self.assertRaisesRegex(ValueError, "duplicate evidence_id"):
            parse_metrics([row(), row(service="different")])

    def test_normalized_duplicate(self):
        with self.assertRaisesRegex(ValueError, "duplicate service"):
            parse_metrics([row(), row(service=" checkout ", evidence_id="another")])


class TestCli(unittest.TestCase):
    def test_default_fixture(self):
        completed = subprocess.run(
            [sys.executable, str(HERE / "run.py")],
            capture_output=True, text=True, check=True,
        )
        expected = json.loads((HERE / "fixtures/expected_report.json").read_text())
        self.assertEqual(json.loads(completed.stdout), expected)
        self.assertEqual(completed.stderr, "")

    def test_missing_file_rejected(self):
        completed = subprocess.run(
            [sys.executable, str(HERE / "run.py"), str(HERE / "nonexistent.json")],
            capture_output=True, text=True,
        )
        self.assertEqual(completed.returncode, 2)
        self.assertEqual(completed.stdout, "")
        self.assertIn("Invalid telemetry", completed.stderr)


if __name__ == "__main__":
    unittest.main()
