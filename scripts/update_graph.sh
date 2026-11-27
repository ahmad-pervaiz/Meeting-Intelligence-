#!/usr/bin/env bash
set -euo pipefail

repo_root=$(git rev-parse --show-toplevel)
cd "$repo_root"

if ! command -v graphify >/dev/null 2>&1; then
  echo "graphify is not installed. Run: python -m pip install -r requirements-dev.txt" >&2
  exit 1
fi

if [[ -f graphify-out/graph.json ]]; then
  graphify . --update
else
  graphify .
fi

echo "Updated graphify-out/GRAPH_REPORT.md, graph.json, and graph.html"
