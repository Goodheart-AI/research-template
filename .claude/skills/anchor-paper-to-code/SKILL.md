---
name: anchor-paper-to-code
description: Check that the paper and the codebase still agree — every method in the paper is implemented, every result follows from the methods as written. Produces a discrepancy report; does not edit the paper or the code.
when_to_use: Periodically as the project matures, and before a writing round with co-authors. Use when asked "does the paper match the code", "check paper against implementation", "anchor paper to code", or "paper-code consistency".
user-invocable: true
context: fork
argument-hint: "[optional: a section, claim, or module to focus on]"
domain: research-method
project_types: [pipeline, within-dist, novel]
criticality: medium
---

# Purpose
The paper is the final product, but most of the work lives in the code — and research drifts: the thing you shipped is not exactly the thing you planned. Those small deviations have to make it *back into the paper*. Agents are good at finding discrepancies between two texts; this skill uses that. It is a **diagnostic, not an editor**: it reports where the paper and the code disagree, then you and the agent diagnose each discrepancy one at a time and decide the fix together. Inform, don't persuade — and don't auto-reconcile, because the "fix" is sometimes a code bug and sometimes a paper error, and only a deliberate look tells which.

# Workflow
1. Locate the paper (`docs/paper/paper.md`, or `paper.tex`) and confirm the codebase is the thing to compare against.
2. **Spawn subagents in parallel** with the prompt in `references/diff-prompt.md`. Split the work two ways (more if the paper is large):
   - **Methods → code:** is every methodological detail in §Methods actually implemented? (datasets, splits, hyperparameters, model aliases, eval protocol, baselines, preprocessing). Flag anything in the paper with no counterpart in the code, and anything in the code that materially differs from what the paper says.
   - **Results → methods:** does every result/number/figure in §Results arise from the methods *as described*? Note subtle math or implementation deviations (a different normalization, an off-by-one in a split, a metric that isn't quite the one the paper names, a number that doesn't trace to any run in `experiments/_index.md`).
3. Subagents return `path:line` evidence and a deviation list — no edits, no prose essays.
4. **Merge into one discrepancy report** (template below), ordered by severity: claim-breaking deviations first.
5. **Walk the discrepancies with the user, one at a time.** For each: is the paper wrong, or is the code wrong? Decide the fix together. Apply fixes only after that decision — and let the implementation/writing happen as its own step, not inside this skill.

# Rules
- Do **not** edit `docs/paper/paper.md`, `paper.tex`, or any source file. This skill only reports.
- One discrepancy at a time when reconciling — batch-fixing hides which deviations are bugs vs. which are stale paper text.
- A discrepancy is not "the paper is wrong" by default. The 80% Bug Rule cuts both ways: the *code* might be the deviation. Diagnose, don't assume.
- Every flagged item needs `path:line` evidence (and the paper line/section). "The methods seem off" is not a finding.
- Subagents are context firewalls: they return compact deviation lists, not full file dumps. Cap their output.
- If the paper is still a skeleton (mostly the template comments), say so and stop — there's nothing to anchor yet.

# Read first
- `docs/paper/paper.md` (or `paper.tex`) — §Methods and §Results especially
- `docs/design_doc.md` — the slow-changing anchor; the paper supersedes it once it exists, but disagreement between them is itself worth flagging
- `experiments/_index.md` — every number in §Results should trace to a run here
- `references/diff-prompt.md` — the canonical prompt to hand the subagents

# Output template
## Paper ↔ Code Discrepancy Report
- **Compared:** [paper file + sections] vs. [codebase / modules].
- **Claim-breaking deviations** (a result wouldn't hold, or a method isn't what's described):
  - [paper §x.y says ...] vs. [`path:line` does ...] — why it matters; candidate fixes (paper edit / code fix / needs investigation).
- **Subtle deviations** (real but probably not claim-breaking — different normalization, naming mismatch, off-by-one):
  - [paper §x.y] vs. [`path:line`] — note.
- **In the paper, not in the code:** methodological details with no implementation found.
- **In the code, not in the paper:** material implementation choices the §Methods doesn't mention.
- **Numbers not traced:** results in §Results with no matching run in `experiments/_index.md`.
- **Reconciliation queue:** the ordered list to walk one-by-one with the user. (No fixes applied yet.)
