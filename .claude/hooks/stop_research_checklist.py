#!/usr/bin/env python3
"""Stop hook: advisory research-hygiene checklist.

ADVISORY ONLY — always exits 0. If there are uncommitted changes or commits
ahead of `main`, prints a short reminder to stdout so the agent sees it before
declaring done. Stays silent (and exits 0) when:
  - git is unavailable or there's no `main` branch
  - running as a subagent (parallel worktree / fleet run)
  - the working tree is clean and nothing is ahead of main

Wire in .claude/settings.json:
    Stop -> python3 .claude/hooks/stop_research_checklist.py
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys


def _is_subagent() -> bool:
    if os.environ.get("CLAUDE_AGENT_ID"):
        return True
    cwd = os.getcwd().replace("\\", "/")
    return "/.worktrees/" in cwd or "/worktrees/" in cwd or "/.git/worktrees/" in cwd


def _git(*args: str) -> tuple[int, str]:
    try:
        proc = subprocess.run(
            ["git", *args],
            capture_output=True,
            text=True,
            timeout=10,
        )
        return proc.returncode, proc.stdout.strip()
    except (subprocess.TimeoutExpired, FileNotFoundError, OSError):
        return 1, ""


def main() -> int:
    # Read & discard the hook payload (Stop hooks receive JSON on stdin).
    try:
        sys.stdin.read()
    except Exception:
        pass

    if _is_subagent():
        return 0
    if shutil.which("git") is None:
        return 0

    # Are we even in a git repo?
    code, _ = _git("rev-parse", "--is-inside-work-tree")
    if code != 0:
        return 0

    # No `main` branch -> nothing to compare against, stay quiet.
    code, _ = _git("rev-parse", "--verify", "--quiet", "refs/heads/main")
    if code != 0:
        return 0

    _, porcelain = _git("status", "--porcelain")
    has_uncommitted = bool(porcelain)

    _, ahead = _git("log", "main..HEAD", "--oneline")
    has_commits = bool(ahead)

    if not has_uncommitted and not has_commits:
        return 0

    lines = [
        "Before you stop — research-hygiene checklist:",
        "  - committed this TODO separately? (each TODO = one commit)",
        "  - updated docs/notes.md with what you learned this run?",
        "  - updated CHANGELOG.md? (this is the persistent cross-session memory)",
        (
            "  - any critical claim in this TODO?"
            " if yes, did /cross-verify run with a different model family?"
        ),
        (
            "  - any load-bearing decision in this TODO?"
            " if yes, drop an entry in docs/adr/ via /adr-write"
        ),
        "  - any new domain term you coined? add it to docs/CONTEXT.md (the glossary)",
        "  - ran ./scripts/verify.sh?",
        "  - wrote docs/handoff.md so the next agent can pick up cold?",
    ]
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
