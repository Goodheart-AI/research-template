#!/usr/bin/env bash
# One-command init for a fresh clone of this research template.
#
# Substitutes cookiecutter-style {{VAR}} placeholders across the canonical files,
# runs `uv sync`, initializes git, and lands the baseline commit.
#
# Usage:
#   ./scripts/bootstrap.sh                          # interactive; prompts for each field
#   ./scripts/bootstrap.sh --name "..." --slug "..." --mission "..." --description "..."
#   ./scripts/bootstrap.sh --help
#
# Idempotent: running a second time detects the bootstrap commit and exits cleanly.

set -euo pipefail

repo_root="$(cd "$(dirname "$0")/.." && pwd)"
cd "$repo_root"

PROJECT_NAME=""
PROJECT_SLUG=""
MISSION_ONE_LINE=""
PROJECT_DESCRIPTION=""

print_help() {
  cat <<'EOF'
Usage: ./scripts/bootstrap.sh [flags]

Flags:
  --name "Human Readable Name"        Project title (e.g. "SAE Probe Transfer Study").
  --slug "kebab-case-slug"            Python package slug. Must match ^[a-z][a-z0-9-]*[a-z0-9]$.
  --mission "One-line mission"        Scientific goal, ≤120 chars.
  --description "Short description"   README first-paragraph blurb, ≤200 chars.
  --help                              Show this help and exit.

Any flag omitted will be prompted for interactively.
EOF
}

# Parse flags
while [ "$#" -gt 0 ]; do
  case "$1" in
    --name)        PROJECT_NAME="${2:-}"; shift 2 ;;
    --slug)        PROJECT_SLUG="${2:-}"; shift 2 ;;
    --mission)     MISSION_ONE_LINE="${2:-}"; shift 2 ;;
    --description) PROJECT_DESCRIPTION="${2:-}"; shift 2 ;;
    --help|-h)     print_help; exit 0 ;;
    *)
      echo "error: unknown flag: $1" >&2
      print_help >&2
      exit 2
      ;;
  esac
done

# Idempotency: if the bootstrap commit already exists, bail out cleanly.
if [ -d .git ] && git log --format=%s 2>/dev/null | grep -q "^chore: initialize .* from ai-safety research template$"; then
  echo "==> already initialized (bootstrap commit detected in git log). Nothing to do."
  exit 0
fi

# Interactive prompts for any missing fields
prompt_if_empty() {
  local var_name="$1" prompt_msg="$2" cur
  cur="$(eval "echo \"\${$var_name}\"")"
  if [ -z "$cur" ]; then
    printf "%s: " "$prompt_msg"
    read -r cur
    eval "$var_name=\"\$cur\""
  fi
}

prompt_if_empty PROJECT_NAME        "Project name (human-readable)"
prompt_if_empty PROJECT_SLUG        "Project slug (kebab-case)"
prompt_if_empty MISSION_ONE_LINE    "Mission (one-line scientific goal, ≤120 chars)"
prompt_if_empty PROJECT_DESCRIPTION "Description (≤200 chars for README)"

# Validation
if [ -z "$PROJECT_NAME" ] || [ -z "$PROJECT_SLUG" ] || [ -z "$MISSION_ONE_LINE" ] || [ -z "$PROJECT_DESCRIPTION" ]; then
  echo "error: all four fields are required (name, slug, mission, description)." >&2
  exit 2
fi

# Slug regex: must start with [a-z], end with [a-z0-9], allow [a-z0-9-] in middle.
if ! printf '%s' "$PROJECT_SLUG" | grep -Eq '^[a-z][a-z0-9-]*[a-z0-9]$'; then
  echo "error: invalid slug: '$PROJECT_SLUG'" >&2
  echo "       slug must match ^[a-z][a-z0-9-]*[a-z0-9]$ (kebab-case, start with letter, end with letter/digit, no leading/trailing/double hyphens enforced by the bookend chars)." >&2
  exit 2
fi

if [ "${#MISSION_ONE_LINE}" -gt 120 ]; then
  echo "warning: mission is ${#MISSION_ONE_LINE} chars (>120). Continuing anyway." >&2
fi
if [ "${#PROJECT_DESCRIPTION}" -gt 200 ]; then
  echo "warning: description is ${#PROJECT_DESCRIPTION} chars (>200). Continuing anyway." >&2
fi

# Files to substitute. Path is relative to repo_root.
files=(
  "AGENTS.md"
  "README.md"
  "pyproject.toml"
  "docs/design_doc.md"
  "docs/paper/paper.md"
)

# Escape replacement strings for sed: escape backslash, ampersand, and the delimiter (|).
sed_escape() {
  printf '%s' "$1" | sed -e 's/[\\&|]/\\&/g'
}

esc_name="$(sed_escape "$PROJECT_NAME")"
esc_slug="$(sed_escape "$PROJECT_SLUG")"
esc_mission="$(sed_escape "$MISSION_ONE_LINE")"
esc_description="$(sed_escape "$PROJECT_DESCRIPTION")"

echo "==> substituting placeholders in ${#files[@]} files"
for f in "${files[@]}"; do
  if [ ! -f "$f" ]; then
    echo "  skip: $f (not found)"
    continue
  fi
  # macOS BSD sed: -i.bak required (GNU sed accepts -i.bak too, so this is portable).
  sed -i.bak \
    -e "s|{{PROJECT_NAME}}|${esc_name}|g" \
    -e "s|{{PROJECT_SLUG}}|${esc_slug}|g" \
    -e "s|{{MISSION_ONE_LINE}}|${esc_mission}|g" \
    -e "s|{{PROJECT_DESCRIPTION}}|${esc_description}|g" \
    "$f"
  rm -f "${f}.bak"
  echo "  done: $f"
done

# Post-substitution validation: check the 4 placeholders this script substitutes are gone
# from the 5 files it targets. Other placeholders ({{RESEARCH_QUESTION}}, {{PROJECT_TYPE}},
# {{PAPER_TITLE_PLACEHOLDER}}, {{CLAIMS_PLACEHOLDER}}) are filled later by /interview, not here.
# Doc-about-placeholders prose (e.g. docs/customization-guide.md) is intentionally untouched.
echo "==> validating bootstrap placeholders substituted"
bootstrap_managed='{{PROJECT_NAME}}|{{PROJECT_SLUG}}|{{MISSION_ONE_LINE}}|{{PROJECT_DESCRIPTION}}'
remaining=""
for f in "${files[@]}"; do
  [ -f "$f" ] || continue
  hits=$(grep -nE "$bootstrap_managed" "$f" 2>/dev/null || true)
  if [ -n "$hits" ]; then
    remaining="${remaining}${f}:\n${hits}\n"
  fi
done
if [ -n "$remaining" ]; then
  echo "error: bootstrap-managed placeholders survived substitution:" >&2
  printf '%b' "$remaining" >&2
  echo "" >&2
  echo "This is a bug in scripts/bootstrap.sh — the sed step did not work as expected." >&2
  exit 3
fi
echo "  ok: {{PROJECT_NAME}}, {{PROJECT_SLUG}}, {{MISSION_ONE_LINE}}, {{PROJECT_DESCRIPTION}} all substituted"

# .env setup — autocopy template, warn if missing keys.
if [ ! -f .env ]; then
  if [ -f .env.example ]; then
    cp .env.example .env
    echo "==> created .env from .env.example — open it and paste your keys"
    echo "    minimum:  ANTHROPIC_API_KEY"
    echo "    recommended: + OPENAI_API_KEY (enables reviewer ≠ implementer)"
    echo "    council: + GOOGLE_API_KEY (enables /cross-verify with 3 providers)"
  else
    echo "==> warning: .env.example not found; skipping .env scaffold"
  fi
fi

# Clean stale .venv (a copied template may carry over a venv with absolute paths from the source location)
if [ -d ".venv" ]; then
  echo "==> removing stale .venv/ (will be recreated by uv sync)"
  rm -rf .venv
fi

echo "==> uv sync"
uv sync

# git init + initial commit. Don't blindly `git add -A` if no changes (avoids a failing commit).
if [ ! -d .git ]; then
  echo "==> git init"
  git init -q
fi

# Stage explicitly so we don't pull in stray files. uv may have updated uv.lock.
git add \
  AGENTS.md \
  README.md \
  pyproject.toml \
  docs/design_doc.md \
  docs/paper/paper.md \
  uv.lock 2>/dev/null || true

# Stage anything else that's currently tracked-and-modified plus the rest of the template tree.
# (`git add -A` is what makes "initial commit of a fresh template" actually capture everything;
# but at this point the only un-tracked content is the template itself — exactly what we want.)
git add -A

# Only commit if there's something staged. `git diff --cached --quiet` returns 0 when no diff.
if git diff --cached --quiet; then
  echo "==> nothing to commit (working tree matches HEAD). Skipping commit."
else
  git commit -qm "chore: initialize ${PROJECT_NAME} from ai-safety research template"
  echo "==> committed: chore: initialize ${PROJECT_NAME} from ai-safety research template"
fi

cat <<EOF

✓ Bootstrap complete. Template initialized for: ${PROJECT_NAME}

Two entry points, pick one:

  Mode A — fast (30 s, agent picks defaults):
      claude
      /quick-start         # stubs design_doc + TODO, commits, you start hacking

  Mode B — grilled (15 min, full setup wizard):
      claude
      /init-project        # interview → curation → warm-start → roadmap → review-plan

Forking an existing codebase first?
      claude
      /reverse-engineer-codebase <path-to-cloned-ref>   # seeds CONTEXT.md + patterns
      then /quick-start (fast) or /init-project (full)

Step-by-step (if you skip both wizards):
      /interview → /derisk → /spec-builder → /plan → /tdd-loop → /verify

Lost mid-project?  /research-rhythm   (routes to the next state)

Before you start:
  1. Fill .env with at least ANTHROPIC_API_KEY. Without a second provider key,
     the anti-cheat reviewer ≠ implementer rule degrades to "same model, fresh
     context" (still useful, but weaker).
  2. Skim WORKFLOW.md (state contract) and .claude/skills/INDEX.md (skill grid).

Method docs:    docs/research-workflow.md   (the method)
State contract: WORKFLOW.md                  (transitions, anti-cheat per state)
Skill index:    .claude/skills/INDEX.md      (one-line per skill)
EOF
