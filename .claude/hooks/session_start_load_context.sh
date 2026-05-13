#!/usr/bin/env bash
# SessionStart hook: inject working-state docs into the agent's context.
#
# Echoes (capped at ~250 lines total):
#   - head -60 of docs/TODO.md          (if present)
#   - tail -30 of docs/progress.md       (if present)
#   - head -60 of the newest docs/handoff*.md (if any)
#
# Robust to missing files: prints nothing for files that don't exist, never errors.
# Skips entirely when running as a subagent (parallel worktree / fleet runs).

set -u

# --- subagent guard: don't fan this out across N parallel agents ---
if [ -n "${CLAUDE_AGENT_ID:-}" ]; then
  exit 0
fi
case "$(pwd)" in
  *.worktrees/*|*/worktrees/*|*/.git/worktrees/*) exit 0 ;;
esac

# --- locate repo root (fall back to CLAUDE_PROJECT_DIR, then cwd) ---
repo_root=""
if command -v git >/dev/null 2>&1; then
  repo_root="$(git rev-parse --show-toplevel 2>/dev/null || true)"
fi
if [ -z "$repo_root" ]; then
  repo_root="${CLAUDE_PROJECT_DIR:-$(pwd)}"
fi
cd "$repo_root" 2>/dev/null || exit 0

MAX_LINES=250
emitted=0

emit() {
  # emit <header> <command...>  — respects the global line cap
  local header="$1"; shift
  [ "$emitted" -ge "$MAX_LINES" ] && return 0
  local body
  body="$("$@" 2>/dev/null || true)"
  [ -z "$body" ] && return 0
  printf '%s\n' "$header"
  emitted=$((emitted + 1))
  local remaining=$((MAX_LINES - emitted))
  printf '%s\n' "$body" | head -n "$remaining"
  local n
  n="$(printf '%s\n' "$body" | head -n "$remaining" | wc -l | tr -d ' ')"
  emitted=$((emitted + n))
}

[ -f docs/TODO.md ] && emit "=== docs/TODO.md ===" head -n 60 docs/TODO.md

if [ -f docs/progress.md ]; then
  emit "=== docs/progress.md (tail) ===" tail -n 30 docs/progress.md
fi

# newest docs/handoff*.md by mtime
latest_handoff=""
for f in docs/handoff*.md; do
  [ -e "$f" ] || continue
  if [ -z "$latest_handoff" ] || [ "$f" -nt "$latest_handoff" ]; then
    latest_handoff="$f"
  fi
done
if [ -n "$latest_handoff" ]; then
  emit "=== latest handoff ($latest_handoff) ===" head -n 60 "$latest_handoff"
fi

exit 0
