import json
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from scripts.run_benchmark import calculate_metrics, run_fixture


class BenchmarkRunnerTests(unittest.TestCase):
    @patch("scripts.run_benchmark.subprocess.run")
    def test_positive_finding_fixture(self, run):
        run.return_value = SimpleNamespace(
            returncode=0,
            stdout=json.dumps({
                "findings": [{
                    "rule_id": "AISG-PYTHON-SQL-INJECTION",
                    "severity": "high",
                    "confidence": "medium"
                }],
                "diagnostics": []
            }),
            stderr=""
        )
        fixture = {
            "id": "SQLI.TEST",
            "path": "corpus/python/sql_injection/fstring_execute.py",
            "category": "python_sql_injection",
            "expectation": "finding",
            "rule_id": "AISG-PYTHON-SQL-INJECTION",
            "severity": "high",
            "confidence": "medium"
        }
        result = run_fixture(fixture, ["aisg"], None)
        self.assertTrue(result["passed"])

    @patch("scripts.run_benchmark.subprocess.run")
    def test_diagnostic_fixture_requires_exit_three_and_code(self, run):
        run.return_value = SimpleNamespace(
            returncode=3,
            stdout=json.dumps({
                "findings": [],
                "diagnostics": [{"code": "AISG-CONFIG-PARSE-ERROR"}]
            }),
            stderr="scan incomplete"
        )
        fixture = {
            "id": "JSON.BAD",
            "path": "corpus/reliability/malformed_config.json",
            "category": "parser_diagnostics",
            "expectation": "diagnostic",
            "diagnostic_code": "AISG-CONFIG-PARSE-ERROR"
        }
        result = run_fixture(fixture, ["aisg"], None)
        self.assertTrue(result["passed"])

    def test_metrics_calculate_precision_and_recall(self):
        results = [
            {"expectation": "finding", "rule_id": "RULE-A", "passed": True},
            {"expectation": "finding", "rule_id": "RULE-A", "passed": False},
            {"expectation": "no_finding", "rule_id": "RULE-A", "passed": True},
            {"expectation": "no_finding", "rule_id": "RULE-A", "passed": False},
            {"expectation": "diagnostic", "rule_id": None, "passed": True}
        ]
        metrics = calculate_metrics(results)["RULE-A"]
        self.assertEqual(metrics["tp"], 1)
        self.assertEqual(metrics["fn"], 1)
        self.assertEqual(metrics["tn"], 1)
        self.assertEqual(metrics["fp"], 1)
        self.assertEqual(metrics["precision"], 0.5)
        self.assertEqual(metrics["recall"], 0.5)
        self.assertEqual(metrics["false_positive_rate"], 0.5)


if __name__ == "__main__":
    unittest.main()
