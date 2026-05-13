#!/usr/bin/env bash
# Scaffold a new experiment folder (experiments/YYMMDD_<name>/) from experiments/_template.md
# and register a stub in experiments/_index.md.
#
# Usage:   ./scripts/new-experiment.sh <short-name> ["one-line description"]
# Example: PHASE=de-risk ./scripts/new-experiment.sh probe_transfer "does the truth probe transfer to a 1B model?"
set -euo pipefail

name="${1:?usage: $0 <short-name> [\"description\"]}"
desc="${2:-TODO: describe this run}"
phase="${PHASE:-de-risk}"   # de-risk | specify | implement
slug="$(printf '%s' "$name" | tr ' ' '_' | tr -cd '[:alnum:]_-')"
stamp="$(date +%y%m%d)"

repo_root="$(cd "$(dirname "$0")/.." && pwd)"
cd "$repo_root"
dir="experiments/${stamp}_${slug}"

if [ -d "$dir" ]; then echo "already exists: $dir" >&2; exit 1; fi
mkdir -p "$dir"
githash="$(git rev-parse --short HEAD 2>/dev/null || echo 'n/a')"
today="$(date +%Y-%m-%d)"

if [ -f experiments/_template.md ]; then
  sed "s/{{NAME}}/${slug}/g; s/{{DATE}}/${today}/g; s/{{GITHASH}}/${githash}/g; s/{{DESC}}/${desc}/g" \
    experiments/_template.md > "$dir/README.md"
else
  cat > "$dir/README.md" <<EOF
# ${slug} — ${desc}

- Date: ${today}
- Git hash: ${githash}
- Phase: ${phase}
- Command:
- Dataset:
- Log path:
- Config:
- Hypothesis tested:
- Observed result:
- Interpretation:
- Next decision:
EOF
fi

touch experiments/_index.md
printf '\n### %s\n- Phase: %s · Git: %s · %s\n- %s\n- Detail: [%s/README.md](%s/README.md)\n' \
  "${stamp}_${slug}" "${phase}" "${githash}" "${today}" "${desc}" "${stamp}_${slug}" "${stamp}_${slug}" \
  >> experiments/_index.md

echo "created ${dir}/README.md  (registered in experiments/_index.md)"
echo "remember: de-risk experiments are disposable — the code doesn't matter, only the result."
