# The compare-paper-to-code prompt

Hand this to a set of subagents, split by section (Methods vs. Results, or finer if the paper is long). It is deliberately close to the Mila phrasing — it works well as written.

---

> Please do a thorough analysis of the Methods and Results sections of the paper, and compare them against the codebase we have developed. Use a set of subagents to do this work in parallel.
>
> Ensure that **all methodological details in the paper are actually implemented in the code** — datasets, splits, preprocessing, model/hyperparameter choices, the evaluation protocol, baselines. Flag anything the paper describes that has no counterpart in the code, and anything in the code that materially differs from what the paper says.
>
> Ensure that **all results presented arise from the methods as described in the paper** — every number, table, and figure should trace to a run (check `experiments/_index.md`) and follow from the methods as written. Note any subtle deviations in the math or implementation from the current code (a different normalization, an off-by-one in a split, a metric that isn't quite the one named, an unstated assumption).
>
> **Do not edit the paper or the code.** Return a discrepancy list only: for each item, the paper section/line, the `path:line` in the code, what the deviation is, and whether it looks claim-breaking or subtle. We will diagnose each deviation together, sequentially, before committing to any fix.

---

## Notes for the dispatcher

- **Split for parallelism.** One subagent on §Methods → code coverage; one on §Results → methods consistency. For a long paper, split further (one subagent per result/claim).
- **Demand evidence.** Every flagged discrepancy needs both anchors: paper `§x.y` (or line) *and* code `path:line`. Reject "seems inconsistent" with no location.
- **Cap output.** Subagents return a deviation list, not file dumps or essays. They are context firewalls.
- **No fixes.** The subagents report; reconciliation is a separate, human-in-the-loop step. A deviation might be a stale paragraph in the paper *or* a bug in the code — don't let a subagent decide which.
- **Also check the design doc.** If `docs/design_doc.md` still exists, a disagreement between it and the paper (or the code) is worth surfacing too — the paper supersedes it, but unexplained drift is a smell.
