#!/usr/bin/env python3
"""Generate reproducible, repository-backed project statistics."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs" / "PROJECT_STATS.md"


def tracked_files() -> list[Path]:
    result = subprocess.run(
        ["git", "ls-files", "-z"],
        cwd=ROOT,
        check=True,
        capture_output=True,
    )
    return [ROOT / item.decode() for item in result.stdout.split(b"\0") if item]


def line_count(paths: list[Path]) -> int:
    total = 0
    for path in paths:
        try:
            total += len(path.read_text(encoding="utf-8", errors="replace").splitlines())
        except OSError:
            continue
    return total


def build_report() -> str:
    files = tracked_files()
    backend = [p for p in files if p.suffix == ".py" and "backend" in p.parts]
    mobile = [p for p in files if p.suffix in {".dart", ".kt", ".kts"} and "mobile" in p.parts]
    tests = [p for p in files if "test" in p.parts or p.name.startswith("test_") or p.name.endswith("_test.dart")]

    test_cases = 0
    endpoints = 0
    for path in files:
        if path.suffix not in {".py", ".dart"}:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        if path in tests:
            test_cases += len(
                re.findall(r"(?m)^(?:async )?def test_|\b(?:test|testWidgets)\s*\(", text)
            )
        if path.suffix == ".py":
            endpoints += len(re.findall(r"@router\.(?:get|post|put|patch|delete)\(", text))

    graph_path = ROOT / "graphify-out" / "graph.json"
    graph = json.loads(graph_path.read_text(encoding="utf-8")) if graph_path.exists() else {}
    nodes = graph.get("nodes", [])
    edges = graph.get("links", graph.get("edges", []))
    communities = {node.get("community") for node in nodes if node.get("community") is not None}

    language_counts = Counter(p.suffix.lstrip(".") or "other" for p in backend + mobile)
    language_summary = ", ".join(f"{name}: {count}" for name, count in sorted(language_counts.items()))

    return f"""# Project Statistics

These figures are generated from tracked repository content by `scripts/project_stats.py`. They measure maintained source and architecture—not activity inflation.

| Metric | Value |
| --- | ---: |
| Backend source files | {len(backend)} |
| Backend source lines | {line_count(backend):,} |
| Mobile source files | {len(mobile)} |
| Mobile source lines | {line_count(mobile):,} |
| Automated test cases | {test_cases} |
| API route handlers | {endpoints} |
| Knowledge-graph nodes | {len(nodes):,} |
| Knowledge-graph edges | {len(edges):,} |
| Architecture communities | {len(communities)} |

Source-file mix: {language_summary}.

## Refresh

```bash
python scripts/project_stats.py
```

CI checks that this report remains synchronized with the tracked source and Graphify output.
"""


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="fail if the report is stale")
    args = parser.parse_args()
    expected = build_report()

    if args.check:
        actual = OUTPUT.read_text(encoding="utf-8") if OUTPUT.exists() else ""
        if actual != expected:
            print("docs/PROJECT_STATS.md is stale; run python scripts/project_stats.py", file=sys.stderr)
            return 1
        return 0

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(expected, encoding="utf-8")
    print(f"Updated {OUTPUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
