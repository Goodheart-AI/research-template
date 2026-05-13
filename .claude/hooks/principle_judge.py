#!/usr/bin/env python3
"""PreToolUse(Write|Edit) hook: LLM-judge sensor for research-mode principles.

Instead of regex-matching graceful-fallback shapes, this hook calls a small,
fast model (the `code_judge` alias in `config/models.json`) and asks it to
evaluate every code edit against the principles in `principles.md`. If the
judge returns BLOCK, the hook exits 2 with structured feedback that Claude
Code injects into the next turn. The agent then sees *why* the edit was
blocked and can fix the root cause — not just dodge a regex.

Design rules:
  - DEFAULT DISABLED. Opt-in via `RESEARCH_GUARD=1`. The judge costs a model
    call per edit; not every session needs it.
  - SUBAGENT SKIP. Mirrors the pattern in `supervisor_lite.py` /
    `stop_research_checklist.py`. With N subagents, the judge runs N× —
    expensive and racy.
  - FAIL OPEN. On any infrastructure failure (timeout, missing key, bad JSON
    response, unresolvable alias), log to stderr and exit 0. Better to miss
    a violation than to block all edits because Gemini is down. The judge
    is a sensor, not a gate.
  - 5-SECOND TIMEOUT. The user is waiting on every edit; we cannot afford
    long latency on a *sensor*.
  - ESCAPE HATCH. `# noqa: research-guard` in the first ~5 lines of new
    content skips the judge for that file. Use sparingly.

Wire in `.claude/settings.json`:
    PreToolUse on Write|Edit -> python3 .claude/hooks/principle_judge.py

Exit codes:
  0 = allow (silent skip, or PASS from judge, or fail-open on infra failure)
  2 = block (BLOCK from judge; stderr carries structured feedback)
"""

from __future__ import annotations

import json
import os
import re
import sys
import threading
from pathlib import Path

# Source-file suffixes the judge will evaluate. Markdown / YAML / JSON / TOML
# are skipped — they're not "code" in the principles-violations sense.
_CODE_SUFFIXES = (".py", ".js", ".ts", ".tsx", ".jsx", ".rs", ".go")

# Minimum content length to bother judging. Below this, the edit is too small
# to meaningfully violate a principle (e.g. fixing a typo, renaming a var).
_MIN_CONTENT_CHARS = 20

# Hard cap on how long the judge call may take. The user is blocked on this
# call; we trade catching a violation for not stalling the IDE.
_JUDGE_TIMEOUT_SEC = 5.0

# Hard cap on prompt size sent to the judge. Very long edits are unusual; if
# they happen, we truncate rather than blow up the judge context.
_MAX_CONTENT_CHARS = 8000

_ESCAPE_HATCH = "noqa: research-guard"


# ---------------------------------------------------------------------------
# Skip predicates


def _is_subagent() -> bool:
    """True when running inside a worktree / fleet subagent.

    Mirrors `.claude/hooks/stop_research_checklist.py:_is_subagent`. Critical:
    with 10+ parallel subagents, the judge would run 10× per turn and cost
    real money. Subagents inherit the parent's principles via their own
    PreToolUse — only the parent session needs the judge sensor.
    """
    if os.environ.get("CLAUDE_AGENT_ID"):
        return True
    cwd = os.getcwd().replace("\\", "/")
    return "/.worktrees/" in cwd or "/worktrees/" in cwd or "/.git/worktrees/" in cwd


def _is_code_file(file_path: object) -> bool:
    if not isinstance(file_path, str):
        return False
    return file_path.lower().endswith(_CODE_SUFFIXES)


def _has_escape_hatch(content: str) -> bool:
    """True if `# noqa: research-guard` appears in the first ~5 lines."""
    head = "\n".join(content.splitlines()[:5])
    return _ESCAPE_HATCH in head


def _extract_new_content(tool_name: str, tool_input: dict) -> str | None:
    """Extract the text that *would* be written. None means "skip".

    Write    -> tool_input.content
    Edit     -> tool_input.new_string
    Anything else (incl. NotebookEdit, MultiEdit) -> None for now.
    """
    if tool_name == "Write":
        c = tool_input.get("content")
        return c if isinstance(c, str) else None
    if tool_name == "Edit":
        c = tool_input.get("new_string")
        return c if isinstance(c, str) else None
    return None


# ---------------------------------------------------------------------------
# Judge prompt construction


def _principles_path() -> Path:
    return Path(__file__).resolve().parent / "principles.md"


def _load_principles() -> str | None:
    path = _principles_path()
    if not path.is_file():
        return None
    try:
        return path.read_text()
    except OSError:
        return None


_SYSTEM_PROMPT = (
    "You are a code review judge for a research codebase. You evaluate every "
    "code edit against a fixed list of research-mode anti-patterns. You return "
    "STRICT JSON only — no prose, no markdown fences. Schema: "
    '{"verdict": "PASS" | "BLOCK", "violations": '
    '[{"principle": "P1"|...|"P8", "evidence": "<exact snippet from the code>", "fix": "<one-line fix>"}]}. '
    "If you see no violations, return {\"verdict\": \"PASS\", \"violations\": []}. "
    "If you see one or more violations, return BLOCK and list ALL of them. "
    "Be specific: quote the exact lines that violate the principle. Do not "
    "hallucinate evidence. Do not soften the verdict to be polite. Do not "
    "add fields to the schema."
)


def _user_prompt(principles: str, file_path: str, content: str) -> str:
    truncated = content[:_MAX_CONTENT_CHARS]
    suffix = "" if len(content) <= _MAX_CONTENT_CHARS else "\n\n... [truncated]"
    return (
        f"# Principles\n\n{principles}\n\n"
        f"---\n\n"
        f"# Edit under review\n\n"
        f"File: `{file_path}`\n\n"
        f"```\n{truncated}{suffix}\n```\n\n"
        f"Return JSON now."
    )


# ---------------------------------------------------------------------------
# Judge invocation


def _call_judge_with_timeout(principles: str, file_path: str, content: str) -> dict | None:
    """Call the `code_judge` alias with a hard timeout.

    Returns the parsed JSON verdict on success, or None on any failure
    (timeout, missing key, transport error, parse failure). Failures are
    logged to stderr but do NOT bubble up — the caller fails open.
    """
    result_container: dict = {"value": None, "err": None}

    def _worker() -> None:
        # model_client walks up from CWD to find config/models.json; the hook
        # may be invoked from anywhere under the repo (or a /tmp test harness),
        # so chdir to the repo root for the duration of the call. We restore
        # the previous CWD in `finally` — the hook process is short-lived but
        # we don't want to leak state if the hook is ever imported.
        original_cwd = os.getcwd()
        repo_root = _find_repo_root()
        try:
            os.chdir(repo_root)
            # Import lazily so the hook process starts fast and missing SDK
            # deps don't kill the hook on import.
            sys.path.insert(0, str(repo_root / "scripts"))
            from model_client import chat as model_chat  # type: ignore[import-not-found]

            response = model_chat(
                task="code_judge",
                prompt=_user_prompt(principles, file_path, content),
                system=_SYSTEM_PROMPT,
                temperature=0.0,
                seed=42,
                max_tokens=1024,
                no_cache=False,
            )
            text = response.get("text") or ""
            parsed = _parse_verdict_json(text)
            result_container["value"] = parsed
        except Exception as e:  # noqa: BLE001 — sensor must not crash the user's edit
            result_container["err"] = f"{type(e).__name__}: {e}"
        finally:
            try:
                os.chdir(original_cwd)
            except OSError:
                pass

    thread = threading.Thread(target=_worker, daemon=True)
    thread.start()
    thread.join(timeout=_JUDGE_TIMEOUT_SEC)

    if thread.is_alive():
        print(
            f"principle_judge: judge call exceeded {_JUDGE_TIMEOUT_SEC}s — failing open.",
            file=sys.stderr,
        )
        return None

    if result_container["err"]:
        print(
            f"principle_judge: judge call failed — failing open. ({result_container['err']})",
            file=sys.stderr,
        )
        return None

    return result_container["value"]


def _parse_verdict_json(text: str) -> dict | None:
    """Extract the JSON verdict from the model's response.

    Some models wrap JSON in ```json fences despite system instructions.
    Strip common wrappers and parse. Return None on any malformed shape.
    """
    if not text:
        return None
    s = text.strip()
    # Strip ```json ... ``` or ``` ... ``` fences if present.
    fence = re.match(r"^```(?:json)?\s*(.*?)\s*```\s*$", s, re.DOTALL)
    if fence:
        s = fence.group(1).strip()
    try:
        obj = json.loads(s)
    except json.JSONDecodeError:
        # Try to salvage: find the outermost {...} substring.
        m = re.search(r"\{.*\}", s, re.DOTALL)
        if not m:
            return None
        try:
            obj = json.loads(m.group(0))
        except json.JSONDecodeError:
            return None

    if not isinstance(obj, dict):
        return None
    verdict = obj.get("verdict")
    if verdict not in ("PASS", "BLOCK"):
        return None
    violations = obj.get("violations", [])
    if not isinstance(violations, list):
        return None
    # Light shape check on each violation; drop malformed entries rather
    # than fail the whole verdict.
    cleaned: list[dict] = []
    for v in violations:
        if not isinstance(v, dict):
            continue
        cleaned.append(
            {
                "principle": str(v.get("principle", "?")),
                "evidence": str(v.get("evidence", ""))[:500],
                "fix": str(v.get("fix", ""))[:300],
            }
        )
    return {"verdict": verdict, "violations": cleaned}


def _find_repo_root() -> Path:
    """Walk up from this file until we hit `config/models.json`.

    Hook lives at `<repo>/.claude/hooks/principle_judge.py`, so we expect to
    find the repo root two levels up. Fall back to walking parents if the
    layout has shifted.
    """
    here = Path(__file__).resolve()
    for candidate in [here.parent.parent.parent, *here.parents]:
        if (candidate / "config" / "models.json").is_file():
            return candidate
    # Last resort: the agent's CWD.
    return Path.cwd()


# ---------------------------------------------------------------------------
# Feedback formatting


def _format_block_feedback(content: str, violations: list[dict]) -> str:
    excerpt = content[:200].rstrip()
    if len(content) > 200:
        excerpt += " ..."

    lines: list[str] = []
    lines.append("principle_judge: blocked by research-mode principle violation")
    lines.append("")
    lines.append("Code under review (excerpt):")
    for raw_line in excerpt.splitlines() or [""]:
        lines.append(f"  {raw_line}")
    lines.append("")
    lines.append("Violations:")
    if not violations:
        lines.append("  (judge returned BLOCK with no itemized violations)")
    else:
        for i, v in enumerate(violations, start=1):
            principle = v.get("principle") or "?"
            evidence = (v.get("evidence") or "").strip()
            fix = (v.get("fix") or "").strip()
            lines.append(f"  {i}. {principle}: {evidence}")
            if fix:
                lines.append(f"     Suggested fix: {fix}")
    lines.append("")
    lines.append(
        "To bypass for this edit's content, prepend `# noqa: research-guard` "
        "in the first 5 lines of the file (escape hatch)."
    )
    lines.append("To disable the judge globally: unset RESEARCH_GUARD.")
    lines.append("")
    lines.append(
        "This is a research codebase — surface bugs loudly. "
        "See docs/research-workflow.md and .claude/hooks/principles.md."
    )
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Main


def main() -> int:
    # GATE 1: explicit opt-in
    guard = os.environ.get("RESEARCH_GUARD", "").strip()
    if guard in ("", "0", "false", "False"):
        return 0

    # Read the tool-call payload before any other work so we exit fast on
    # parse failure (mirrors other PreToolUse hooks in this template).
    try:
        payload = json.load(sys.stdin)
    except Exception:
        return 0

    # GATE 2: subagent skip
    if _is_subagent():
        return 0

    tool_name = payload.get("tool_name") or ""
    tool_input = payload.get("tool_input") or {}
    if not isinstance(tool_input, dict):
        return 0

    # GATE 3: only Write|Edit (NotebookEdit / MultiEdit out of scope this iteration)
    if tool_name not in ("Write", "Edit"):
        return 0

    file_path = tool_input.get("file_path") or tool_input.get("path")
    if not _is_code_file(file_path):
        return 0

    content = _extract_new_content(tool_name, tool_input)
    if content is None or len(content) < _MIN_CONTENT_CHARS:
        return 0

    # GATE 4: per-file escape hatch
    if _has_escape_hatch(content):
        return 0

    # GATE 5: principles file present?
    principles = _load_principles()
    if not principles:
        print(
            "principle_judge: principles.md missing — failing open.",
            file=sys.stderr,
        )
        return 0

    # Call the judge with a hard timeout. None == failure -> fail open.
    verdict = _call_judge_with_timeout(principles, str(file_path), content)
    if verdict is None:
        return 0

    if verdict.get("verdict") == "BLOCK":
        feedback = _format_block_feedback(content, verdict.get("violations", []))
        print(feedback, file=sys.stderr)
        return 2

    # PASS — silent allow.
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
