---
name: golden-principles-audit
description: Periodic drift sweep over the research repo. Reports — does not auto-fix. Five categories — AGENTS.md drift, artifact-hierarchy drift, paper↔code drift signal, reward-hacking surface, CONTEXT.md / ADR coherence — and writes a dated report under `docs/agent-learnings/`. Garbage-collection pattern as a skill, not a hook.
when_to_use: Weekly cadence, before any major commit or push, when the repo feels "drifty", or right after a multi-agent run finishes. Triggers on "audit the repo", "drift sweep", "is this clean", "golden principles", "gc the project".
user-invocable: true
argument-hint: "[optional: --category drift|hierarchy|paper|reward|context to scope]"
domain: research-method
project_types: [pipeline, within-dist, novel]
criticality: medium
---

# Purpose
Hooks catch point-in-time violations (alias enforcement on each edit, secret scan on each commit). They don't catch *cumulative drift* — AGENTS.md slowly growing past 100 lines, `docs/notes.md` never compacted, terms used in the paper but missing from `docs/CONTEXT.md`, claims marked "verified" with no `verify.sh` trace anywhere, orphan experiment folders. This skill is the periodic sweep. It **reports**. It does not auto-fix. Humans (and the next agent) decide what to fix; fixing is a separate, intentional act through `/plan` and `/review`.

# Workflow
1. Determine scope: full audit (default) or single category via `--category`. The five categories are AGENTS.md drift, artifact-hierarchy drift, paper↔code drift, reward-hacking surface, CONTEXT/ADR coherence.
2. For each in-scope category, run the mechanical checks in `references/audit-checklist.md`. The checklist gives the exact `rg`, `grep`, `wc`, `find`, and `git` commands — run them, count matches, cite `path:line`.
3. Classify each finding by severity:
   - **P0 — block-shipping**: paper claims with no implementation; hardcoded model IDs outside `config/models.json`; reward-hacking smells (`except: pass`, fabricated synthetic data, swallowed exceptions); direct provider imports outside `scripts/model_client.py`.
   - **P1 — fix-soon**: AGENTS.md > 100 lines; missing ADR for a decision flagged in `docs/design_doc.md`; `docs/notes.md` > 300 lines unsynced; ADR index gaps/duplicates; stale `docs/anchor-report.md` with new paper claims.
   - **P2 — style**: terms in paper/design doc missing from `docs/CONTEXT.md`; stale `docs/handoff.md` (> 7 days untouched); orphan experiment folders not in `experiments/_index.md`.
4. Write the report to `docs/agent-learnings/$(date +%F)-golden-principles-audit.md` with sections: **Summary**, **P0 findings**, **P1 findings**, **P2 findings**, **Recommended next actions** (which skills to invoke — e.g. "/anchor-paper-to-code", "/adr-write for the deviation in design_doc.md§3", "/plan + /review to remove the `except: pass` in `evaluate.py:87`").
5. Print a summary table to stdout: `Found N findings: P0=A, P1=B, P2=C. Report: docs/agent-learnings/YYYY-MM-DD-golden-principles-audit.md`.

# Rules
- **Report, don't fix.** Auto-fix is a separate, intentional act — runs through `/plan` and `/review`. This skill does not edit code.
- Cite specific `path:line` (or `path` + line count) in *every* finding. A finding without a citation is gossip.
- For greps, count instances. "Found 3 `try/except: pass` in `evaluate.py:42`, `evaluate.py:87`, `train.py:112`."
- Skip these paths: `.claude/`, `.git/`, `.venv/`, `__pycache__/`, `node_modules/`, `tests/test_*` (test mocks may legitimately use `assert True` or synthetic fixtures).
- The audit script (`.claude/hooks/golden_principles_gc.py`, Wave 2) is the mechanical engine; this skill orchestrates it, adds human-readable framing, and writes the dated report. If the script doesn't exist yet, run the commands from `references/audit-checklist.md` directly.
- One report per run, dated. Don't overwrite older reports — the history is the value.
- If a category turns up zero findings, say so explicitly in the report. Silent absence and "I didn't check" look identical otherwise.

# Read first
- `references/audit-checklist.md` — the exact `rg`/`grep`/`wc`/`find`/`git` commands and severity thresholds.
- `AGENTS.md` — for the current ≤100-line target and the Common Traps list (Section 9).
- `docs/CONTEXT.md`, `docs/adr/index.md` — for coherence checks.
- `docs/safety-patterns.md` — for the reward-hacking surface enumeration this audit cross-checks.

# Anti-patterns
- **Auto-fixing.** Wrong skill. Hand findings to `/plan` and `/review`.
- **Reporting without citations.** "AGENTS.md is too long" is gossip; "AGENTS.md is 142 lines (target ≤100), trim sections 4 and 9" is a finding.
- **Treating P0 as "those can wait".** They're P0 because they're contamination surface — a `except: pass` makes every downstream `/verify` lie.
- **Running the audit and skipping the report.** The dated file in `docs/agent-learnings/` is the artifact; an in-chat summary doesn't persist into the next session.
- **Auditing `.venv/`, `node_modules/`, or `.git/`.** Stay inside the project's working set. The greps below already exclude these.
- **Re-running the audit when nothing has changed.** State changes via skill invocations (`/plan`, `/review`, etc.), not via re-running `/golden-principles-audit`. If the last report is from today and nothing has been committed, read that one.
