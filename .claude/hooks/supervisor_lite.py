#!/usr/bin/env python3
"""Supervisor-lite hook: blocks heavy commands and routes through coordinator.

A simplified version of enforce_turbo_typecheck.py for research repos.
Blocks direct execution of heavy verification commands and suggests
the coordinator path instead.

Wire in .claude/settings.json:
    PreToolUse on Bash -> python3 .claude/hooks/supervisor_lite.py
"""

from __future__ import annotations

import json
import re
import sys

HEAVY_PATTERNS = [
    r"\bruff\s+(check|format)\s+\.",  # repo-wide ruff
    r"\bpytest\b(?!.*-q\s+tests/\w)",  # full pytest (allow scoped)
    r"\bpyright\b",  # full type check
    r"\bmypy\b",  # full type check
    r"\bsemgrep\b",  # security scan
    r"\bverify\.sh\b",  # canonical verify
]


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except Exception:
        return 0

    command = payload.get("tool_input", {}).get("command") or ""

    # Allow if routed through coordinator
    if "COORDINATOR_BYPASS" in command:
        return 0

    # Allow scoped commands (single file or directory)
    # e.g., "uv run ruff check src/my_file.py" is fine
    # "uv run ruff check ." is heavy
    for pattern in HEAVY_PATTERNS:
        if re.search(pattern, command):
            response = {
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": "deny",
                    "permissionDecisionReason": (
                        "This command runs repo-wide and can be expensive. "
                        "Use the coordinator instead:\n"
                        "  uv run python scripts/coordinator.py enqueue verify\n"
                        "  uv run python scripts/coordinator.py run-now\n\n"
                        "Or scope the command to specific files:\n"
                        "  uv run ruff check src/my_file.py\n"
                        "  uv run pytest -q tests/test_specific.py"
                    ),
                }
            }
            print(json.dumps(response))
            return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
