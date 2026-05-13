#!/usr/bin/env python3
import json
import re
import sys


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except Exception:
        return 0

    command = payload.get("tool_input", {}).get("command") or payload.get("command") or ""

    blocked_patterns = [
        r"\bpip3?\s+install\b",
        r"\bpython\s+-m\s+pip\s+install\b",
        r"\bpoetry\s+(add|install)\b",
        r"\bconda\s+install\b",
        r"\bmamba\s+install\b",
    ]

    for pattern in blocked_patterns:
        if re.search(pattern, command):
            response = {
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": "deny",
                    "permissionDecisionReason": (
                        "This repo uses uv for Python package management. "
                        "Use `uv add ...`, `uv sync`, or `uv run ...` instead of "
                        "pip, Poetry, Conda, or Mamba."
                    ),
                    "additionalContext": (
                        "If you need a new dependency, explain why it is needed, "
                        "then use uv to add it."
                    ),
                }
            }
            print(json.dumps(response))
            return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
