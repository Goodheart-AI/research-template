#!/usr/bin/env python3
"""PreToolUse(Bash) hook: block clearly destructive commands.

Conservative by design: a false block is mildly annoying; a missed `rm -rf` or
`git reset --hard` can destroy a research run. When in doubt, allow (exit 0).

Wire in .claude/settings.json:
    PreToolUse on Bash -> python3 .claude/hooks/pre_bash_block_destructive.py

Exit codes:
  0 = allow (no output)
  2 = block (one-line reason on stderr)
"""

from __future__ import annotations

import json
import re
import sys

# Paths it's OK to `rm -rf`: scratch / cache / build / venv-ish things.
_SAFE_RM_TARGET = re.compile(
    r"""
    ^(?:\./)?                       # optional leading ./
    (?:
        /?tmp(?:/.*)?               # /tmp, tmp/...
      | \.?cache(?:/.*)?            # cache, .cache/...
      | (?:[\w./-]*/)?\.cache(?:/.*)?
      | (?:[\w./-]*/)?__pycache__(?:/.*)?
      | (?:[\w./-]*/)?node_modules(?:/.*)?
      | (?:[\w./-]*/)?\.venv(?:/.*)?
      | (?:[\w./-]*/)?venv(?:/.*)?
      | (?:[\w./-]*/)?\.pytest_cache(?:/.*)?
      | (?:[\w./-]*/)?\.ruff_cache(?:/.*)?
      | (?:[\w./-]*/)?\.mypy_cache(?:/.*)?
      | (?:[\w./-]*/)?dist(?:/.*)?
      | (?:[\w./-]*/)?build(?:/.*)?
      | (?:[\w./-]*/)?\.next(?:/.*)?
      | (?:[\w./-]*/)?coverage(?:/.*)?
      | (?:[\w./-]*/)?\.coverage
      | (?:[\w./-]*/)?\.tmp(?:/.*)?
      | /var/folders/.*             # macOS tempdir
      | \$\{?TMPDIR\}?(?:/.*)?
    )$
    """,
    re.VERBOSE,
)

# rm -rf <target...>  — capture everything after the flags.
_RM_RF = re.compile(r"\brm\s+(?:-\w*\s+)*(?:-[a-zA-Z]*[rR][a-zA-Z]*f|-[a-zA-Z]*f[a-zA-Z]*[rR]|--recursive\s+--force|--force\s+--recursive)\b\s*(?P<targets>.*)")

# git reset --hard
_GIT_RESET_HARD = re.compile(r"\bgit\s+reset\b[^\n;|&]*\s--hard\b")

# git clean -f / -fd / -xfd ...
_GIT_CLEAN_F = re.compile(r"\bgit\s+clean\b[^\n;|&]*\s-[a-zA-Z]*f")

# git checkout -- .  /  git restore .  /  git restore --staged .  (whole tree)
_GIT_CHECKOUT_DOT = re.compile(r"\bgit\s+checkout\s+(?:--\s+)?(?:\.|:/)\s*(?:$|[;|&])")
_GIT_RESTORE_DOT = re.compile(r"\bgit\s+restore\s+(?:(?:--staged|--worktree|--source\S*)\s+)*(?:\.|:/)\s*(?:$|[;|&])")

# git push --force / --force-with-lease  to main / master
_GIT_PUSH_FORCE = re.compile(r"\bgit\s+push\b[^\n;|&]*\s(?:-f|--force(?:-with-lease)?(?:=\S*)?)\b")
_MAIN_REF = re.compile(r"\b(?:main|master|HEAD:main|HEAD:master)\b")


def _split_targets(blob: str) -> list[str]:
    # crude shell-ish split; stop at command separators.
    blob = re.split(r"[;|&\n]", blob, maxsplit=1)[0]
    return [t for t in re.split(r"\s+", blob.strip()) if t and not t.startswith("-")]


def _block(reason: str) -> int:
    print(reason, file=sys.stderr)
    return 2


def _check(command: str) -> int:
    # rm -rf
    m = _RM_RF.search(command)
    if m:
        targets = _split_targets(m.group("targets") or "")
        if not targets:
            return _block(
                "Blocked: `rm -rf` with no explicit target is too dangerous. "
                "If you really mean it, run it yourself outside the agent."
            )
        for t in targets:
            stripped = t.strip("'\"")
            # `*`, `/`, `~`, `.`, `..` etc. — never auto-allow.
            if not _SAFE_RM_TARGET.match(stripped):
                return _block(
                    f"Blocked: `rm -rf {t}` may delete real work. Only tmp/cache/build/.venv-ish "
                    "paths are auto-allowed. If you really mean it, run it yourself outside the agent."
                )
        return 0  # all targets are scratch dirs

    if _GIT_RESET_HARD.search(command):
        return _block(
            "Blocked: `git reset --hard` discards uncommitted work. "
            "If you really mean it, run it yourself outside the agent."
        )

    if _GIT_CLEAN_F.search(command):
        return _block(
            "Blocked: `git clean -f` deletes untracked files permanently. "
            "If you really mean it, run it yourself outside the agent."
        )

    if _GIT_CHECKOUT_DOT.search(command) or _GIT_RESTORE_DOT.search(command):
        return _block(
            "Blocked: `git checkout -- .` / `git restore .` discards every local change. "
            "Revert specific files instead, or run it yourself outside the agent."
        )

    if _GIT_PUSH_FORCE.search(command) and _MAIN_REF.search(command):
        return _block(
            "Blocked: force-pushing to main/master rewrites shared history. "
            "If you really mean it, run it yourself outside the agent."
        )

    return 0


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except Exception:
        return 0  # can't parse -> don't block

    command = payload.get("tool_input", {}).get("command") or payload.get("command") or ""
    if not isinstance(command, str) or not command.strip():
        return 0

    try:
        return _check(command)
    except Exception:
        # never let a hook bug block the user — but this is the *destructive* gate,
        # so prefer to be visible about the failure rather than silently allow.
        print("pre_bash_block_destructive: internal error, allowing command.", file=sys.stderr)
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
