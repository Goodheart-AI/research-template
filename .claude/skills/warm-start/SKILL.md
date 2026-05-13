---
name: warm-start
description: Clone 1-3 existing research codebases into references/, analyze each for architecture and patterns worth porting, and populate AGENTS.md §References.
when_to_use: 'At project init (called by /init-project) OR mid-project when you discover a relevant codebase ("oh, this paper has code"). Per Mila blog: "Empty repo = huge generation space. Find the closest repo and start there."'
user-invocable: true
disable-model-invocation: true
argument-hint: "<github-url> [<github-url> ...]"
domain: core
project_types: [pipeline, within-dist, novel]
criticality: high
---

# Purpose
Empty repos invite the model to hallucinate architecture. Real research starts by cloning the closest existing codebase, reading it critically, and porting only what fits. Per the Mila Quebec blog: "Change the few lines you actually need. Don't refactor it. It's a reference, not your codebase." This skill makes that step structured and reproducible.

# Workflow

For each URL in the arguments (max 3), in sequence:

1. **License check.** Run `gh api repos/<owner>/<repo>/license --jq .license.spdx_id`. Compare against `references/license-allowlist.md`. If whitelisted: proceed. If greylisted (GPL/AGPL/LGPL): warn the user that *porting code* makes their downstream same-licensed; offer reference-only mode. If rejected (no LICENSE / proprietary / "view-source"): refuse to clone unless the user explicitly overrides.

2. **Shallow clone.** `git clone --depth 50 <url> references/<derived-name>/`. Derive `<name>` as the repo name (last URL segment, kebab-case). If `references/<name>/` already exists, ask before overwriting.

3. **Analyze.** Follow `references/analyze-protocol.md` end-to-end. Read README, pyproject/setup/package.json, the top-level dir tree (2 levels), and the named entry points. Produce `references/<name>/_summary.md` with the seven sections in the protocol — *concrete*, with real paths and one-liner reasons.

4. **Update AGENTS.md §References.** Append a bullet of the form:
   `- references/<name>/ — <one-line why we cloned this>. Source: <url> (<license>). Commit: <short-sha>.`

5. **Write a `docs/notes.md` entry** dated today. Format: `## Warm-start <YYYY-MM-DD>` followed by 3-5 bullets capturing the key takeaways across all cloned repos (not a paste of each summary — the synthesis).

6. **Commit.** `git add -A && git commit -m "warm-start: pulled <names> into references/"`. The commit message MUST mention every cloned repo by name so future bisects can trace ported lines back to their source.

# Rules
- Shallow clone only. Full history is rarely useful for a reference; `git fetch --unshallow` is one command away if needed.
- Do NOT copy code into `src/` during warm-start. That is a *separate, deliberate* step by the user after reading `_summary.md`. Warm-start populates `references/`, not `src/`.
- Every commit that later ports code from a reference MUST mention the source repo + commit hash in its message. See attribution norms in `references/license-allowlist.md`.
- If a URL is not a GitHub URL (e.g. GitLab, HF Hub), the license-check step changes — fall back to reading the LICENSE file directly after clone, and refuse if absent.
- Cap at 3 URLs per invocation. More than 3 means the analysis loses focus; run the skill twice if you really need 6.

# Read first
- `references/license-allowlist.md` — license rules + attribution norms
- `references/analyze-protocol.md` — the structured analysis prompt + a worked example

# Anti-patterns
- Cloning without checking the license — proprietary code in `references/` taints the whole repo.
- Producing a vague `_summary.md` ("this is a transformer library, looks well-organized") — the point of the summary is *specific paths worth porting*, not vibes.
- Skipping the AGENTS.md update — future agents won't know the reference exists and will re-derive its patterns from scratch.
- Copying files into `src/` in the same commit as the clone — mixes "imported context" with "we wrote this".
