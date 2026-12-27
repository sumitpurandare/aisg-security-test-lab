# AISG Security Test Lab

Independent, controlled regression corpus for **AI Security Gate (AISG)**.

This repository is intentionally separate from the AISG product repository. It contains synthetic fixtures for testing scanner detection, false positives, parser diagnostics, report redaction, and policy behaviour. Do not place real credentials, production data, or exploitable third-party targets here.

## Goals

1. Measure detection quality per rule, not just total finding counts.
2. Maintain paired positive and negative fixtures to expose false positives.
3. Cover malformed and boundary inputs so scanner failures are visible.
4. Make every fixture traceable to an expected rule, severity, confidence, and rationale.
5. Keep the corpus deterministic, synthetic, and safe to run locally or in CI.

## Structure

- `corpus/`: synthetic input fixtures grouped by category.
- `manifest/`: machine-readable expected outcomes and schema.
- `docs/`: methodology, contribution guide, and safety rules.
- `scripts/`: manifest validation and benchmark execution.

## Run locally

With AISG installed and available as the `aisg` command:

```bash
python scripts/validate_manifest.py
python -m unittest discover -s tests -v
python scripts/run_benchmark.py --aisg-command aisg
```

To run directly from an AISG source checkout without installing it:

```bash
python scripts/run_benchmark.py --aisg-command "python -m aisg" --aisg-repo ../ai-security-gate
```

The runner scans each fixture independently, checks the expected rule or diagnostic, and writes `results/benchmark-latest.json`. A non-zero result means one or more labelled expectations did not match or the scanner could not be run.

CI checks out the AISG repository, installs it from source, validates the manifest, runs the runner's unit tests, executes the full fixture benchmark, and uploads the JSON report as an artifact.

## Initial categories

- Python dynamic SQL (positive and parameterized negative cases)
- Secrets and credential-like strings (synthetic markers only)
- Prompt injection patterns (direct and benign quoted examples)
- MCP/tool permission and mutable-reference configuration
- Unsafe shell execution configuration
- Parser and scan-reliability edge cases

## Status

This is a starter corpus. No precision/recall claims should be made until fixture labels have been reviewed and a repeatable evaluation has been recorded over a broader corpus. Metrics are reported per rule and are not a product-wide accuracy claim.

## Safety

All strings and code are synthetic. Fixtures are not intended to connect to services, access real systems, or use valid secrets. See [Safety and contribution guide](docs/CONTRIBUTING.md).
