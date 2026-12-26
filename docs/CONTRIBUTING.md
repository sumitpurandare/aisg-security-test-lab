# Contributing fixtures safely

- Use synthetic values only; never commit live API keys, passwords, tokens, private certificates, or customer data.
- Keep examples local and non-executing. Do not add payloads that contact external hosts, download malware, persist, evade detection, or access real resources.
- Do not include exploit chains against real products or vulnerable third-party targets.
- Every fixture must be added to `manifest/fixtures.json` with a unique ID, expected outcome, and rationale.
- Include both positive and negative examples where applicable.
- Keep fixtures minimal and deterministic. Avoid dependencies unless the parser requires them.
- Preserve a clear distinction between security findings and scan diagnostics.
- Run the manifest/schema validation before submitting changes.
