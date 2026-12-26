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
- `scripts/`: validation and future AISG integration helpers.

## Initial categories

- Python dynamic SQL (positive and parameterized negative cases)
- Secrets and credential-like strings (synthetic markers only)
- Prompt injection patterns (direct and benign quoted examples)
- MCP/tool permission and mutable-reference configuration
- Unsafe shell execution configuration
- Parser and scan-reliability edge cases

## Status

The initial repository scaffold and first benchmark fixtures are being established. No precision/recall claims should be made until a labelled corpus has been reviewed and a repeatable evaluation run has been recorded.

## Safety

All strings and code are synthetic. Fixtures are not intended to connect to services, access real systems, or use valid secrets. See [Safety and contribution guide](docs/CONTRIBUTING.md).
