# Benchmark methodology

## Evaluation units

A fixture is one labelled input file with one expected outcome:

- `finding`: the designated rule should be reported.
- `no_finding`: the designated rule should not be reported.
- `diagnostic`: the scanner should report an analysis diagnostic (for example, malformed input).

Fixtures should be small, deterministic, and independently understandable. Add paired negative examples for each detection family.

## Metrics

For finding fixtures, report true positives (TP), false positives (FP), true negatives (TN), and false negatives (FN) against the manifest labels.

- Precision = TP / (TP + FP)
- Recall = TP / (TP + FN)
- False-positive rate = FP / (FP + TN)

Track diagnostics separately: expected diagnostics emitted, unexpected diagnostics, and silent parser failures.

Do not combine parser diagnostics with security detections into one accuracy score. Report metrics per rule and corpus version. State sample sizes and fixture exclusions.

## Review process

1. A contributor proposes a fixture and rationale.
2. A second reviewer checks the expected outcome and whether it is a duplicate.
3. The fixture is added to the manifest.
4. The evaluation runner records AISG version, rule/policy version, platform, Python version, and corpus commit.
5. Results are stored as CI artifacts or committed summaries; never overwrite historical measurements.

## Limits

This corpus is a regression aid, not proof of security or exploitability. Static pattern matching cannot establish reachability, attacker control, or runtime impact without deeper analysis. Never publish performance claims from this starter set.
