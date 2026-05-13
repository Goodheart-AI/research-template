#!/usr/bin/env python3
"""PreToolUse(Write|Edit|MultiEdit) hook: keep model IDs out of code.

Blocks edits to source files (.py/.ts/.js/.ipynb) that either import a provider
SDK directly or hardcode a model name string literal. Resolve models via
config/models.json aliases instead (see docs/style-guide.md).

Markdown / docs pass through — they're allowed to mention model names.
Default-allow on any parse uncertainty.

Wire in .claude/settings.json:
    PreToolUse on Write|Edit|MultiEdit -> python3 .claude/hooks/enforce_model_aliases.py

Exit codes:
  0 = allow (no output)
  2 = block (one-line reason on stderr)
"""

from __future__ import annotations

import json
import re
import sys

_SOURCE_SUFFIXES = (".py", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".ipynb")

# The canonical wrapper IS the single legal home for raw provider SDK imports
# and provider/model literals. Edits to these files pass straight through.
# See config/models.json:policy.wrapper_path.
_WHITELIST_FILES = frozenset(
    {
        "scripts/model_client.py",
        "tests/test_model_client.py",
    }
)

# Provider SDK imports (Python + JS/TS).
_SDK_IMPORT = re.compile(
    r"""(?:
        ^\s*import\s+(?:anthropic|openai)\b
      | ^\s*from\s+(?:anthropic|openai)\b
      | ^\s*import\s+google\.generativeai\b
      | ^\s*from\s+google\.generativeai\b
      | \bfrom\s+['"](?:@anthropic-ai/sdk|openai)['"]
      | \brequire\(\s*['"](?:@anthropic-ai/sdk|openai)['"]\s*\)
    )""",
    re.VERBOSE | re.MULTILINE,
)

# Hardcoded model-name string literals — must be inside quotes to match.
_MODEL_LITERAL = re.compile(
    r"""['"`]\s*(?:
        claude-3[\w.-]*
      | claude-(?:opus|sonnet|haiku)-4[\w.-]*
      | gpt-[45][\w.-]*
      | gpt-4o[\w.-]*
      | gemini-1\.5[\w.-]*
      | gemini-2[\w.-]*
      | o1-[\w.-]*
      | o3-[\w.-]*
      | o4-[\w.-]*
      | grok-[0-9][\w.-]*
      | meta-llama/llama-[\w./-]*
      | qwen/qwen-[\w./-]*
      | deepseek/deepseek-[\w./-]*
      | mistralai/mistral-[\w./-]*
    )\s*['"`]""",
    re.VERBOSE,
)

_REASON = (
    "Blocked: don't hardcode model IDs or import provider SDKs directly. "
    "Resolve models via config/models.json aliases — see docs/style-guide.md."
)


def _new_text_chunks(tool_name: str, tool_input: dict) -> list[str]:
    """Extract the text that *would* be written, across Write/Edit/MultiEdit shapes."""
    chunks: list[str] = []
    if tool_name == "Write":
        c = tool_input.get("content")
        if isinstance(c, str):
            chunks.append(c)
    elif tool_name == "Edit":
        c = tool_input.get("new_string")
        if isinstance(c, str):
            chunks.append(c)
    elif tool_name == "MultiEdit":
        for edit in tool_input.get("edits", []) or []:
            if isinstance(edit, dict):
                c = edit.get("new_string")
                if isinstance(c, str):
                    chunks.append(c)
    # Unknown tool name but recognizable fields — be permissive and still scan.
    if not chunks:
        for key in ("content", "new_string"):
            c = tool_input.get(key)
            if isinstance(c, str):
                chunks.append(c)
        for edit in tool_input.get("edits", []) or []:
            if isinstance(edit, dict) and isinstance(edit.get("new_string"), str):
                chunks.append(edit["new_string"])
    return chunks


def _is_source_file(path: object) -> bool:
    if not isinstance(path, str):
        return False
    return path.lower().endswith(_SOURCE_SUFFIXES)


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except Exception:
        return 0  # can't parse -> allow

    tool_name = payload.get("tool_name") or ""
    tool_input = payload.get("tool_input") or {}
    if not isinstance(tool_input, dict):
        return 0

    file_path = tool_input.get("file_path") or tool_input.get("path")
    if not _is_source_file(file_path):
        return 0  # markdown / config / unknown -> allow

    # The canonical wrapper (and its tests) are allowed raw SDK + literals.
    if isinstance(file_path, str):
        normalized = file_path.lstrip("./").replace("\\", "/")
        if any(normalized.endswith(w) for w in _WHITELIST_FILES):
            return 0

    for text in _new_text_chunks(tool_name, tool_input):
        if not text:
            continue
        if _SDK_IMPORT.search(text) or _MODEL_LITERAL.search(text):
            print(_REASON, file=sys.stderr)
            return 2

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
