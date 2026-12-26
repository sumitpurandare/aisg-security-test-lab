#!/usr/bin/env python3
"""Validate AISG test-lab fixture paths and manifest structure."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "manifest" / "fixtures.json"
SCHEMA = ROOT / "manifest" / "schema.json"


def main() -> int:
    try:
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"manifest load failed: {exc}", file=sys.stderr)
        return 2

    if manifest.get("schema_version") != schema.get("properties", {}).get("schema_version", {}).get("const"):
        print("unsupported manifest schema_version", file=sys.stderr)
        return 2

    seen: set[str] = set()
    errors: list[str] = []
    for fixture in manifest.get("fixtures", []):
        fixture_id = fixture.get("id", "")
        if not re.fullmatch(r"[A-Z0-9][A-Z0-9._-]+", fixture_id):
            errors.append(f"invalid fixture id: {fixture_id!r}")
        if fixture_id in seen:
            errors.append(f"duplicate fixture id: {fixture_id}")
        seen.add(fixture_id)

        rel = Path(fixture.get("path", ""))
        if rel.is_absolute() or ".." in rel.parts:
            errors.append(f"unsafe fixture path for {fixture_id}: {rel}")
            continue
        target = ROOT / rel
        if not target.is_file():
            errors.append(f"fixture file missing for {fixture_id}: {rel}")
        if fixture.get("expectation") not in {"finding", "no_finding", "diagnostic"}:
            errors.append(f"invalid expectation for {fixture_id}")

        outcome = fixture.get("expectation")
        if outcome == "finding" and not fixture.get("rule_id"):
            errors.append(f"finding fixture has no rule_id: {fixture_id}")
        if outcome != "finding" and fixture.get("rule_id") and outcome == "diagnostic":
            errors.append(f"diagnostic fixture should not use a security rule_id: {fixture_id}")

    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(f"Validated {len(seen)} fixture entries.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
