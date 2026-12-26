#!/usr/bin/env python3
"""Run the labelled AISG fixture corpus and report detection quality."""
from __future__ import annotations

import argparse
import json
import os
import shlex
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "manifest" / "fixtures.json"


def load_manifest() -> dict:
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    if data.get("schema_version") != "1.0" or not isinstance(data.get("fixtures"), list):
        raise ValueError("Unsupported or malformed fixture manifest")
    return data


def run_fixture(fixture: dict, command: list[str], aisg_repo: Path | None) -> dict:
    fixture_path = ROOT / fixture["path"]
    if not fixture_path.is_file():
        raise FileNotFoundError(f"Fixture does not exist: {fixture['path']}")

    env = os.environ.copy()
    cwd = None
    if aisg_repo:
        repo = aisg_repo.resolve()
        if not repo.is_dir():
            raise FileNotFoundError(f"AISG repository does not exist: {repo}")
        cwd = str(repo)
        source_path = str(repo / "src")
        env["PYTHONPATH"] = source_path + os.pathsep + env.get("PYTHONPATH", "")

    completed = subprocess.run(
        command + ["scan", str(fixture_path), "--format", "json"],
        cwd=cwd,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    if completed.returncode not in (0, 1, 3):
        raise RuntimeError(
            f"AISG command failed for {fixture['id']} (exit {completed.returncode}): "
            f"{completed.stderr.strip() or completed.stdout.strip()}"
        )
    try:
        report = json.loads(completed.stdout)
    except json.JSONDecodeError as exc:
        raise RuntimeError(
            f"AISG returned invalid JSON for {fixture['id']}: {exc}"
        ) from exc

    findings = report.get("findings", [])
    diagnostics = report.get("diagnostics", [])
    expectation = fixture["expectation"]
    rule_id = fixture.get("rule_id")

    if expectation == "finding":
        matches = [item for item in findings if item.get("rule_id") == rule_id]
        passed = bool(matches)
        actual = f"found {len(matches)} finding(s) for {rule_id}"
        if passed and fixture.get("severity"):
            passed = any(item.get("severity") == fixture["severity"] for item in matches)
            actual += f"; expected severity {fixture['severity']}"
        if passed and fixture.get("confidence"):
            passed = any(item.get("confidence") == fixture["confidence"] for item in matches)
            actual += f"; expected confidence {fixture['confidence']}"
    elif expectation == "no_finding":
        matches = (
            [item for item in findings if item.get("rule_id") == rule_id]
            if rule_id else findings
        )
        passed = not matches
        actual = "no matching findings" if passed else f"unexpected {len(matches)} finding(s)"
    elif expectation == "diagnostic":
        expected_code = fixture.get("diagnostic_code")
        matches = [
            item for item in diagnostics
            if expected_code is None or item.get("code") == expected_code
        ]
        passed = bool(matches) and completed.returncode == 3
        actual = (
            f"diagnostic {expected_code} emitted"
            if passed else f"expected diagnostic {expected_code}; exit={completed.returncode}"
        )
    else:
        raise ValueError(f"Unknown expectation for {fixture['id']}: {expectation}")

    return {
        "id": fixture["id"],
        "category": fixture["category"],
        "expectation": expectation,
        "rule_id": rule_id,
        "passed": passed,
        "actual": actual,
        "finding_count": len(findings),
        "diagnostic_codes": sorted({item.get("code", "unknown") for item in diagnostics}),
    }


def calculate_metrics(results: list[dict]) -> dict:
    counts = defaultdict(lambda: {"tp": 0, "fp": 0, "tn": 0, "fn": 0})
    for result in results:
        if result["expectation"] not in ("finding", "no_finding"):
            continue
        key = result["rule_id"] or "ALL_FINDINGS"
        bucket = counts[key]
        if result["expectation"] == "finding":
            bucket["tp" if result["passed"] else "fn"] += 1
        else:
            bucket["tn" if result["passed"] else "fp"] += 1

    metrics = {}
    for rule_id, values in counts.items():
        tp, fp, tn, fn = (values[name] for name in ("tp", "fp", "tn", "fn"))
        metrics[rule_id] = {
            **values,
            "precision": round(tp / (tp + fp), 4) if tp + fp else None,
            "recall": round(tp / (tp + fn), 4) if tp + fn else None,
            "false_positive_rate": round(fp / (fp + tn), 4) if fp + tn else None,
        }
    return metrics


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--aisg-command",
        default="aisg",
        help='AISG executable/command, e.g. "aisg" or "python -m aisg"',
    )
    parser.add_argument(
        "--aisg-repo",
        type=Path,
        help="AISG source repository; adds its src/ directory to PYTHONPATH",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "results" / "benchmark-latest.json",
        help="JSON result path (default: results/benchmark-latest.json)",
    )
    args = parser.parse_args()

    try:
        manifest = load_manifest()
        command = shlex.split(args.aisg_command)
        if not command:
            raise ValueError("--aisg-command cannot be empty")
        results = [
            run_fixture(fixture, command, args.aisg_repo)
            for fixture in manifest["fixtures"]
        ]
        metrics = calculate_metrics(results)
    except (OSError, ValueError, RuntimeError, json.JSONDecodeError) as exc:
        print(f"benchmark failed: {exc}", file=sys.stderr)
        return 2

    passed = sum(item["passed"] for item in results)
    report = {
        "schema_version": "1.0",
        "fixture_count": len(results),
        "passed": passed,
        "failed": len(results) - passed,
        "metrics": metrics,
        "results": results,
        "note": (
            "Starter corpus only. Metrics are not a product-wide accuracy claim; "
            "review fixture labels and expand the corpus before publishing them."
        ),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    print(f"AISG benchmark: {passed}/{len(results)} fixtures passed")
    for rule_id, values in metrics.items():
        print(
            f"{rule_id}: TP={values['tp']} FP={values['fp']} "
            f"TN={values['tn']} FN={values['fn']} "
            f"precision={values['precision']} recall={values['recall']}"
        )
    print(f"Report: {args.output}")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
