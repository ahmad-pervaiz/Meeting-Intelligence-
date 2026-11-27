# Architecture Knowledge Graph

Graphify turns the tracked code, documentation, blueprint, and visual assets into a navigable architecture graph. The committed outputs make structural review possible without requiring a local Graphify installation.

## Shareable outputs

| File | Purpose |
| --- | --- |
| [`graphify-out/graph.html`](../graphify-out/graph.html) | Interactive browser visualization |
| [`graphify-out/GRAPH_REPORT.md`](../graphify-out/GRAPH_REPORT.md) | Plain-language architecture audit |
| [`graphify-out/graph.json`](../graphify-out/graph.json) | GraphRAG-ready nodes, relationships, and communities |

Local caches, manifests, interpreter paths, and intermediate extraction chunks are intentionally ignored because they are machine-specific or reproducible.

## Refresh the graph

```bash
python -m pip install -r requirements-dev.txt
./scripts/update_graph.sh
python scripts/project_stats.py
```

Set `GEMINI_API_KEY` or `GOOGLE_API_KEY` when refreshing semantic extraction for documents and images. Code extraction remains deterministic and does not require an API key.

## Current graph

- 685 graph nodes
- 980 graph edges
- 45 labeled architecture communities
- 59 detected source, documentation, PDF, image, workflow, and support files

The latest integrity check found no dangling endpoints, missing endpoints, self-loops, or collapsed endpoint pairs in the merged extraction.

The PDF blueprint was read as four pages by the semantic extractor. The local Graphify installation did not include its optional `pypdf` integration during initial detection; future refreshes should install the PDF extra if deeper native PDF extraction is required.
