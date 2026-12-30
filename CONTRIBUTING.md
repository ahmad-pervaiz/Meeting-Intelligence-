# Contributing

Thank you for helping improve Meeting Intelligence. Contributions should be focused, tested, and documented.

## Development setup

1. Fork the repository and branch from `dev`.
2. Configure the backend from `backend/.env.example`; never commit secrets.
3. Install backend dependencies with `pip install -r backend/requirements.txt`.
4. Install mobile dependencies with `cd mobile && flutter pub get`.

## Quality checks

Run the checks relevant to your change before opening a pull request:

```bash
PYTHONPATH=. pytest backend/tests/test_pipeline.py -v
cd mobile && flutter analyze && flutter test
python scripts/project_stats.py --check
```

For architecture changes, refresh the knowledge graph:

```bash
graphify . --update
```

Commit only the shareable Graphify outputs: `graph.json`, `graph.html`, and `GRAPH_REPORT.md`.

## Pull requests

- Use a concise conventional commit subject such as `feat:`, `fix:`, `test:`, `docs:`, or `chore:`.
- Keep each commit meaningful and independently reviewable.
- Explain the problem, solution, validation, and any operational impact.
- Add or update tests for behavior changes.
- Update documentation and project statistics when architecture or scope changes.
- Do not include generated runtime data, credentials, databases, recordings, PDFs, or model caches.

By participating, you agree to follow the [Code of Conduct](CODE_OF_CONDUCT.md).
