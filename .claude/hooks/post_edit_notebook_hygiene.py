#!/usr/bin/env python3
"""PostToolUse(Write|Edit|MultiEdit) hook: strip Jupyter notebook outputs.

Keeps `.ipynb` diffs reviewable: after any edit to a notebook, clears each code
cell's `outputs` and resets `execution_count` to null, then rewrites the file.

Safe by construction:
  - only touches files ending in `.ipynb`
  - any JSON/IO error -> do nothing, exit 0
  - skips for subagents (this is a PostToolUse hook; the parent session handles it)

Wire in .claude/settings.json:
    PostToolUse on Write|Edit|MultiEdit -> python3 .claude/hooks/post_edit_notebook_hygiene.py
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path


def _is_subagent() -> bool:
    if os.environ.get("CLAUDE_AGENT_ID"):
        return True
    cwd = os.getcwd().replace("\\", "/")
    return (
        "/.worktrees/" in cwd
        or "/worktrees/" in cwd
        or "/.git/worktrees/" in cwd
    )


def _resolve_path(payload: dict) -> str | None:
    tool_input = payload.get("tool_input") or {}
    tool_response = payload.get("tool_response") or {}
    for src in (tool_input, tool_response):
        if not isinstance(src, dict):
            continue
        for key in ("file_path", "filePath", "path"):
            val = src.get(key)
            if isinstance(val, str) and val:
                return val
    return None


def main() -> int:
    if _is_subagent():
        return 0

    try:
        payload = json.load(sys.stdin)
    except Exception:
        return 0

    file_path = _resolve_path(payload)
    if not file_path or not file_path.lower().endswith(".ipynb"):
        return 0

    path = Path(file_path)
    if not path.exists() or not path.is_file():
        return 0

    try:
        raw = path.read_text(encoding="utf-8")
        nb = json.loads(raw)
    except (OSError, ValueError, UnicodeDecodeError):
        return 0

    if not isinstance(nb, dict) or not isinstance(nb.get("cells"), list):
        return 0

    changed = False
    for cell in nb["cells"]:
        if not isinstance(cell, dict) or cell.get("cell_type") != "code":
            continue
        if cell.get("outputs") not in ([], None):
            cell["outputs"] = []
            changed = True
        elif "outputs" not in cell:
            cell["outputs"] = []
            changed = True
        if cell.get("execution_count") is not None:
            cell["execution_count"] = None
            changed = True
        elif "execution_count" not in cell:
            cell["execution_count"] = None
            changed = True

    if not changed:
        return 0

    try:
        # Preserve trailing newline if the original had one.
        text = json.dumps(nb, indent=1, ensure_ascii=False)
        if raw.endswith("\n"):
            text += "\n"
        path.write_text(text, encoding="utf-8")
    except OSError:
        return 0

    response = {
        "hookSpecificOutput": {
            "hookEventName": "PostToolUse",
            "additionalContext": (
                f"Stripped cell outputs from {path.name} to keep the notebook diff "
                "reviewable. Re-read the file before relying on its exact contents."
            ),
        }
    }
    print(json.dumps(response))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
