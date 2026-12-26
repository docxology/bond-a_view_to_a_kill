# Testing

The test suite is part of the tracked source and should run offline with real files or deterministic fixtures.

```bash
uv sync --extra dev --frozen
uv run pytest tests/ --cov=src --cov-fail-under=90 -q
```

## Related gates

```bash
uv run ruff check src/ scripts/ tests/ && uv run ruff format --check src/ scripts/ tests/ && uv run mypy src/ scripts/
uv run python scripts/vendor.py --check
uv run python scripts/z_generate_manuscript_variables.py
python scripts/refresh_hydrated_manuscript.py
```

See [../verification.md](../verification.md) for expected scope and
[../manuscript/README.md](../manuscript/README.md) for manuscript checks.
