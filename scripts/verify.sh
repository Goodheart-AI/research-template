#!/usr/bin/env bash
set -euo pipefail

# Self-guard: when coordinator is available and --full is requested,
# route through it to prevent multiple agents running verification simultaneously.
if [[ "${1:-}" == "--full" ]] && [[ -f scripts/coordinator.py ]]; then
  if [[ "${COORDINATOR_BYPASS:-}" != "1" ]]; then
    echo "Routing --full through coordinator (prevents multi-agent resource contention)..."
    uv run python scripts/coordinator.py enqueue verify
    uv run python scripts/coordinator.py run-now
    exit $?
  fi
fi

# Fast verification lane
echo "=== Format check ==="
uv run ruff format --check .

echo "=== Lint check ==="
uv run ruff check .

echo "=== Tests ==="
if [ -d tests ]; then
  uv run pytest -q
else
  echo "No tests directory found; skipping pytest."
fi

echo "=== Verify complete ==="
